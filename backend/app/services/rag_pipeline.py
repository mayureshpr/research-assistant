"""
LlamaIndex RAG pipeline for intelligent document querying.
Provides context-aware responses with source citations and advanced query processing.
"""

from typing import List, Dict, Any, Optional
import logging
from pathlib import Path

from llama_index.core import (
    VectorStoreIndex, 
    StorageContext,
    Document as LlamaDocument,
    ServiceContext
)
from llama_index.core.query_engine import RetrieverQueryEngine
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.core.response_synthesizers import get_response_synthesizer
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI
from llama_index.vector_stores.chroma import ChromaVectorStore

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.core.config import settings
from app.services.vector_store import VectorStore

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGPipeline:
    """Advanced RAG pipeline using LlamaIndex for intelligent document querying."""
    
    def __init__(self):
        """Initialize the LlamaIndex RAG pipeline with OpenAI and Chroma."""
        self.vector_store_service = VectorStore()
        
        # Initialize LlamaIndex components
        self._setup_llm()
        self._setup_embeddings()
        self._setup_vector_store()
        self._setup_service_context()
        self._setup_query_engine()
        
    def _setup_llm(self) -> None:
        """Configure OpenAI LLM for response generation."""
        if settings.openai_api_key:
            self.llm = OpenAI(
                api_key=settings.openai_api_key,
                model="gpt-3.5-turbo",
                temperature=0.1,  # Low temperature for factual responses
                max_tokens=1000
            )
        else:
            self.llm = None
            logger.warning("No OpenAI API key provided. RAG responses will be limited.")
    
    def _setup_embeddings(self) -> None:
        """Configure OpenAI embeddings for document indexing."""
        if settings.openai_api_key:
            self.embed_model = OpenAIEmbedding(
                api_key=settings.openai_api_key,
                model="text-embedding-ada-002"
            )
        else:
            self.embed_model = None
            logger.warning("No OpenAI API key provided. Using default embeddings.")
    
    def _setup_vector_store(self) -> None:
        """Setup ChromaDB vector store for LlamaIndex."""
        # Initialize Chroma client (reuse existing directory)
        persist_directory = Path(settings.vector_store_dir)
        persist_directory.mkdir(parents=True, exist_ok=True)
        
        chroma_client = chromadb.PersistentClient(
            path=str(persist_directory)
        )
        
        # Get the existing collection
        chroma_collection = chroma_client.get_or_create_collection(
            name="documents"
        )
        
        # Create LlamaIndex vector store
        self.vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
        
    def _setup_service_context(self) -> None:
        """Configure LlamaIndex service context with our models."""
        # Create service context with our LLM and embedding model
        self.service_context = ServiceContext.from_defaults(
            llm=self.llm,
            embed_model=self.embed_model,
            chunk_size=1000,
            chunk_overlap=200
        )
        
    def _setup_query_engine(self) -> None:
        """Setup the query engine for document retrieval and response synthesis."""
        try:
            # Create storage context with our vector store
            storage_context = StorageContext.from_defaults(vector_store=self.vector_store)
            
            # Create or load the vector index
            self.index = VectorStoreIndex.from_vector_store(
                vector_store=self.vector_store,
                storage_context=storage_context,
                service_context=self.service_context
            )
            
            # Configure retriever
            retriever = VectorIndexRetriever(
                index=self.index,
                similarity_top_k=5  # Retrieve top 5 most relevant chunks
            )
            
            # Configure response synthesizer
            response_synthesizer = get_response_synthesizer(
                response_mode="tree_summarize",  # Good for longer contexts
                service_context=self.service_context
            )
            
            # Create query engine
            self.query_engine = RetrieverQueryEngine(
                retriever=retriever,
                response_synthesizer=response_synthesizer
            )
            
            logger.info("RAG pipeline initialized successfully")
            
        except Exception as e:
            logger.error(f"Error setting up query engine: {e}")
            self.query_engine = None
    
    async def query_documents(
        self, 
        query: str, 
        include_sources: bool = True,
        max_sources: int = 3
    ) -> Dict[str, Any]:
        """
        Query documents using LlamaIndex RAG pipeline.
        Returns comprehensive response with sources and metadata.
        """
        if not self.query_engine:
            return {
                "response": "RAG pipeline not available. Please check OpenAI API key configuration.",
                "sources": [],
                "confidence": 0.0,
                "query": query
            }
        
        if not query.strip():
            return {
                "response": "Please provide a valid query.",
                "sources": [],
                "confidence": 0.0,
                "query": query
            }
        
        try:
            # Execute query using LlamaIndex
            response = self.query_engine.query(query)
            
            # Extract source information
            sources = []
            if include_sources and hasattr(response, 'source_nodes'):
                for i, source_node in enumerate(response.source_nodes[:max_sources]):
                    source_info = {
                        "chunk_id": source_node.node_id,
                        "content": source_node.text[:300] + "..." if len(source_node.text) > 300 else source_node.text,
                        "score": float(source_node.score) if hasattr(source_node, 'score') else 0.0,
                        "metadata": {}
                    }
                    
                    # Extract metadata if available
                    if hasattr(source_node, 'metadata'):
                        metadata = source_node.metadata or {}
                        source_info["metadata"] = {
                            "filename": metadata.get("filename", ""),
                            "document_id": metadata.get("document_id", ""),
                            "title": metadata.get("title", ""),
                            "chunk_index": metadata.get("chunk_index", 0)
                        }
                    
                    sources.append(source_info)
            
            # Calculate confidence based on source scores
            confidence = 0.0
            if sources:
                scores = [s.get("score", 0.0) for s in sources]
                confidence = sum(scores) / len(scores) if scores else 0.0
            
            return {
                "response": str(response.response),
                "sources": sources,
                "confidence": confidence,
                "query": query,
                "model_used": "gpt-3.5-turbo" if self.llm else "none"
            }
            
        except Exception as e:
            logger.error(f"Error processing query '{query}': {e}")
            return {
                "response": f"Error processing query: {str(e)}",
                "sources": [],
                "confidence": 0.0,
                "query": query
            }
    
    def add_documents_to_index(self, documents: List[Dict[str, Any]]) -> bool:
        """
        Add new documents to the LlamaIndex vector store.
        Documents should have 'content' and 'metadata' fields.
        """
        if not self.index:
            logger.error("Index not initialized")
            return False
        
        try:
            # Convert to LlamaIndex documents
            llama_docs = []
            for doc in documents:
                llama_doc = LlamaDocument(
                    text=doc["content"],
                    metadata=doc.get("metadata", {})
                )
                llama_docs.append(llama_doc)
            
            # Add to index
            for doc in llama_docs:
                self.index.insert(doc)
            
            logger.info(f"Added {len(llama_docs)} documents to index")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents to index: {e}")
            return False
    
    def get_index_stats(self) -> Dict[str, Any]:
        """Get statistics about the LlamaIndex vector store."""
        try:
            # Get stats from our vector store service
            stats = self.vector_store_service.get_collection_stats()
            
            return {
                "total_chunks": stats.get("total_chunks", 0),
                "estimated_documents": stats.get("estimated_documents", 0),
                "index_type": "VectorStoreIndex",
                "vector_store": "ChromaDB",
                "embedding_model": "text-embedding-ada-002" if self.embed_model else "default",
                "llm_model": "gpt-3.5-turbo" if self.llm else "none"
            }
            
        except Exception as e:
            logger.error(f"Error getting index stats: {e}")
            return {
                "error": str(e),
                "total_chunks": 0,
                "estimated_documents": 0
            }