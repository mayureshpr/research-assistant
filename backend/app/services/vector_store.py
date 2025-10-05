"""
Vector store service using Chroma for document embeddings and similarity search.
Handles text chunking, embedding generation, and semantic search functionality.
"""

from typing import List, Dict, Any, Optional 
from pathlib import Path

import chromadb
import tiktoken
from openai import OpenAI

from app.core.config import settings


class VectorStore:
    """Service for managing document embeddings and similarity search."""
    
    def __init__(self):
        """Initialize Chroma vector store and OpenAI client."""
        # Initialize OpenAI client
        if settings.openai_api_key:
            self.openai_client = OpenAI(api_key=settings.openai_api_key)
        else:
            self.openai_client = None
            
        # Initialize Chroma database
        self.persist_directory = Path(settings.vector_store_dir)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        
        # Create Chroma client with persistence
        self.chroma_client = chromadb.PersistentClient(
            path=str(self.persist_directory)
        )
        
        # Get or create collection for documents
        self.collection = self.chroma_client.get_or_create_collection(
            name="documents",
            metadata={"description": "Research assistant document collection"}
        )
        
        # Initialize tokenizer for text chunking
        self.tokenizer = tiktoken.get_encoding("cl100k_base")  # GPT-4 tokenizer
    
    def _chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Split text into overlapping chunks based on token count.
        Uses tiktoken to ensure chunks don't exceed token limits.
        """
        # Encode text to tokens
        tokens = self.tokenizer.encode(text)
        
        chunks = []
        start = 0
        
        while start < len(tokens):
            # Calculate end position for this chunk
            end = start + chunk_size
            
            # Extract chunk tokens
            chunk_tokens = tokens[start:end]
            
            # Decode back to text
            chunk_text = self.tokenizer.decode(chunk_tokens)
            
            # Only add non-empty chunks
            if chunk_text.strip():
                chunks.append(chunk_text.strip())
            
            # Move start position (with overlap)
            start = end - overlap
            
            # Break if we've processed all tokens
            if end >= len(tokens):
                break
        
        return chunks
    
    def _generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts using OpenAI.
        Returns list of embedding vectors.
        """
        if not self.openai_client:
            # Return dummy embeddings for testing without API key
            return [[0.0] * 1536 for _ in texts]  # OpenAI embeddings are 1536-dimensional
        
        try:
            response = self.openai_client.embeddings.create(
                model="text-embedding-ada-002",
                input=texts
            )
            
            embeddings = []
            for embedding_data in response.data:
                embeddings.append(embedding_data.embedding)
            
            return embeddings
            
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            # Return dummy embeddings as fallback
            return [[0.0] * 1536 for _ in texts]
    
    def add_document(
        self, 
        document_id: str, 
        text_content: str, 
        metadata: Dict[str, Any]
    ) -> int:
        """
        Add a document to the vector store.
        Chunks the text and creates embeddings for each chunk.
        Returns the number of chunks created.
        """
        # Split text into chunks
        chunks = self._chunk_text(text_content)
        
        if not chunks:
            return 0
        
        # Generate embeddings for all chunks
        embeddings = self._generate_embeddings(chunks)
        
        # Prepare data for Chroma
        chunk_ids = []
        chunk_metadatas = []
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"{document_id}_chunk_{i}"
            chunk_metadata = {
                **metadata,
                "document_id": document_id,
                "chunk_index": i,
                "chunk_text": chunk[:200] + "..." if len(chunk) > 200 else chunk  # Preview
            }
            
            chunk_ids.append(chunk_id)
            chunk_metadatas.append(chunk_metadata)
        
        # Add to Chroma collection
        self.collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=chunk_metadatas
        )
        
        return len(chunks)
    
    def search_documents(
        self, 
        query: str, 
        num_results: int = 5,
        document_ids: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant document chunks using semantic similarity.
        Returns list of matching chunks with metadata and similarity scores.
        """
        if not query.strip():
            return []
        
        # Generate embedding for query
        query_embedding = self._generate_embeddings([query])[0]
        
        # Prepare filter for specific documents if provided
        where_filter = None
        if document_ids:
            where_filter = {"document_id": {"$in": document_ids}}
        
        # Search in Chroma collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=num_results,
            where=where_filter,
            include=["documents", "metadatas", "distances"]
        )
        
        # Format results
        search_results = []
        for i in range(len(results["ids"][0])):
            result = {
                "chunk_id": results["ids"][0][i],
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "similarity_score": 1.0 - results["distances"][0][i]  # Convert distance to similarity
            }
            search_results.append(result)
        
        return search_results
    
    def delete_document(self, document_id: str) -> bool:
        """
        Remove all chunks for a specific document from the vector store.
        Returns True if successful.
        """
        try:
            # Get all chunk IDs for this document
            results = self.collection.get(
                where={"document_id": document_id},
                include=["ids"]
            )
            
            if results["ids"]:
                # Delete all chunks for this document
                self.collection.delete(ids=results["ids"])
                return True
            
            return False
            
        except Exception as e:
            print(f"Error deleting document {document_id}: {e}")
            return False
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store collection."""
        try:
            count = self.collection.count()
            
            # Get sample of documents to analyze
            if count > 0:
                sample = self.collection.peek(limit=min(10, count))
                unique_docs = set()
                
                for metadata in sample.get("metadatas", []):
                    if metadata and "document_id" in metadata:
                        unique_docs.add(metadata["document_id"])
                
                return {
                    "total_chunks": count,
                    "estimated_documents": len(unique_docs),
                    "collection_name": self.collection.name
                }
            
            return {
                "total_chunks": 0,
                "estimated_documents": 0,
                "collection_name": self.collection.name
            }
            
        except Exception as e:
            print(f"Error getting collection stats: {e}")
            return {
                "total_chunks": 0,
                "estimated_documents": 0,
                "error": str(e)
            }