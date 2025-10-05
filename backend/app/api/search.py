"""
Search API endpoints for semantic document search.
Provides query processing and similarity search functionality.
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timezone

from app.services.vector_store import VectorStore

router = APIRouter()


class SearchQuery(BaseModel):
    """Request model for document search."""
    query: str = Field(..., description="Search query text")
    num_results: int = Field(default=5, ge=1, le=20, description="Number of results to return")
    document_ids: Optional[List[str]] = Field(None, description="Filter by specific document IDs")


class SearchResult(BaseModel):
    """Response model for search results."""
    chunk_id: str = Field(..., description="Unique chunk identifier")
    content: str = Field(..., description="Text content of the chunk")
    similarity_score: float = Field(..., description="Similarity score (0-1)")
    document_id: str = Field(..., description="Source document ID")
    filename: str = Field(..., description="Source filename")
    title: Optional[str] = Field(None, description="Document title")
    chunk_index: int = Field(..., description="Chunk position in document")


class SearchResponse(BaseModel):
    """Complete search response with results and metadata."""
    query: str = Field(..., description="Original search query")
    results: List[SearchResult] = Field(..., description="Search results")
    total_results: int = Field(..., description="Number of results returned")
    search_time_ms: float = Field(..., description="Search execution time in milliseconds")


class VectorStoreStats(BaseModel):
    """Vector store statistics."""
    total_chunks: int = Field(..., description="Total number of text chunks")
    estimated_documents: int = Field(..., description="Estimated number of documents")
    collection_name: str = Field(..., description="Collection name")


def get_vector_store() -> VectorStore:
    """Dependency to get vector store instance."""
    return VectorStore()


@router.post("/search", response_model=SearchResponse)
async def search_documents(
    search_query: SearchQuery,
    vector_store: VectorStore = Depends(get_vector_store)
) -> SearchResponse:
    """
    Search for relevant document chunks using semantic similarity.
    Supports filtering by specific document IDs.
    """
    if not search_query.query.strip():
        raise HTTPException(
            status_code=422,
            detail="Search query cannot be empty"
        )
    
    # Record search start time
    start_time = datetime.now(timezone.utc)
    
    try:
        # Perform vector search
        search_results = vector_store.search_documents(
            query=search_query.query,
            num_results=search_query.num_results,
            document_ids=search_query.document_ids
        )
        
        # Calculate search time
        end_time = datetime.now(timezone.utc)
        search_time_ms = (end_time - start_time).total_seconds() * 1000
        
        # Format results
        formatted_results = []
        for result in search_results:
            metadata = result["metadata"]
            formatted_result = SearchResult(
                chunk_id=result["chunk_id"],
                content=result["content"],
                similarity_score=result["similarity_score"],
                document_id=metadata.get("document_id", ""),
                filename=metadata.get("filename", ""),
                title=metadata.get("title"),
                chunk_index=metadata.get("chunk_index", 0)
            )
            formatted_results.append(formatted_result)
        
        return SearchResponse(
            query=search_query.query,
            results=formatted_results,
            total_results=len(formatted_results),
            search_time_ms=search_time_ms
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/search", response_model=SearchResponse)
async def search_documents_get(
    q: str = Query(..., description="Search query"),
    limit: int = Query(5, ge=1, le=20, description="Number of results"),
    doc_ids: Optional[str] = Query(None, description="Comma-separated document IDs"),
    vector_store: VectorStore = Depends(get_vector_store)
) -> SearchResponse:
    """
    GET endpoint for document search (alternative to POST).
    Useful for simple queries and testing.
    """
    # Parse document IDs if provided
    document_ids = None
    if doc_ids:
        document_ids = [doc_id.strip() for doc_id in doc_ids.split(",") if doc_id.strip()]
    
    # Create search query object
    search_query = SearchQuery(
        query=q,
        num_results=limit,
        document_ids=document_ids
    )
    
    # Use the same search logic
    return await search_documents(search_query, vector_store)


@router.get("/stats", response_model=VectorStoreStats)
async def get_vector_store_stats(
    vector_store: VectorStore = Depends(get_vector_store)
) -> VectorStoreStats:
    """
    Get statistics about the vector store.
    Shows total chunks and estimated document count.
    """
    try:
        stats = vector_store.get_collection_stats()
        
        return VectorStoreStats(
            total_chunks=stats.get("total_chunks", 0),
            estimated_documents=stats.get("estimated_documents", 0),
            collection_name=stats.get("collection_name", "documents")
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get vector store stats: {str(e)}"
        )


@router.delete("/documents/{document_id}")
async def delete_document_from_vector_store(
    document_id: str,
    vector_store: VectorStore = Depends(get_vector_store)
) -> dict:
    """
    Remove a document from the vector store.
    Deletes all chunks associated with the document.
    """
    try:
        success = vector_store.delete_document(document_id)
        
        if success:
            return {"message": f"Document {document_id} removed from vector store"}
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Document {document_id} not found in vector store"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete document: {str(e)}"
        )