"""
RAG query API endpoints for intelligent document querying.
Provides advanced question-answering with source citations and context.
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

from app.services.rag_pipeline import RAGPipeline

router = APIRouter()


class QueryRequest(BaseModel):
    """Request model for RAG queries."""
    question: str = Field(..., description="Question to ask about the documents")
    include_sources: bool = Field(default=True, description="Include source citations in response")
    max_sources: int = Field(default=3, ge=1, le=10, description="Maximum number of sources to include")
    document_ids: Optional[List[str]] = Field(None, description="Filter by specific document IDs")


class SourceInfo(BaseModel):
    """Information about a source document chunk."""
    chunk_id: str = Field(..., description="Unique chunk identifier")
    content: str = Field(..., description="Relevant text content")
    score: float = Field(..., description="Relevance score")
    filename: str = Field(..., description="Source filename")
    document_id: str = Field(..., description="Source document ID")
    title: Optional[str] = Field(None, description="Document title")
    chunk_index: int = Field(..., description="Chunk position in document")


class QueryResponse(BaseModel):
    """Response model for RAG queries."""
    question: str = Field(..., description="Original question")
    answer: str = Field(..., description="Generated answer")
    sources: List[SourceInfo] = Field(..., description="Source citations")
    confidence: float = Field(..., description="Confidence score (0-1)")
    model_used: str = Field(..., description="LLM model used for generation")
    response_time_ms: float = Field(..., description="Response time in milliseconds")


class ConversationMessage(BaseModel):
    """Single message in a conversation."""
    role: str = Field(..., description="Message role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    sources: Optional[List[SourceInfo]] = Field(None, description="Sources for assistant messages")


class ConversationRequest(BaseModel):
    """Request for conversational RAG queries."""
    messages: List[ConversationMessage] = Field(..., description="Conversation history")
    include_sources: bool = Field(default=True, description="Include source citations")
    max_sources: int = Field(default=3, ge=1, le=10, description="Maximum sources")


class RAGStats(BaseModel):
    """RAG pipeline statistics."""
    total_chunks: int = Field(..., description="Total text chunks in index")
    estimated_documents: int = Field(..., description="Estimated number of documents")
    index_type: str = Field(..., description="Type of vector index")
    vector_store: str = Field(..., description="Vector store backend")
    embedding_model: str = Field(..., description="Embedding model used")
    llm_model: str = Field(..., description="Language model used")


def get_rag_pipeline() -> RAGPipeline:
    """Dependency to get RAG pipeline instance."""
    return RAGPipeline()


@router.post("/query", response_model=QueryResponse)
async def query_documents(
    query_request: QueryRequest,
    rag_pipeline: RAGPipeline = Depends(get_rag_pipeline)
) -> QueryResponse:
    """
    Ask questions about uploaded documents using advanced RAG.
    Returns intelligent answers with source citations and confidence scores.
    """
    if not query_request.question.strip():
        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty"
        )
    
    # Record query start time
    start_time = datetime.now(timezone.utc)
    
    try:
        # Execute RAG query
        result = await rag_pipeline.query_documents(
            query=query_request.question,
            include_sources=query_request.include_sources,
            max_sources=query_request.max_sources
        )
        
        # Calculate response time
        end_time = datetime.now(timezone.utc)
        response_time_ms = (end_time - start_time).total_seconds() * 1000
        
        # Format sources
        formatted_sources = []
        for source in result.get("sources", []):
            metadata = source.get("metadata", {})
            formatted_source = SourceInfo(
                chunk_id=source.get("chunk_id", ""),
                content=source.get("content", ""),
                score=source.get("score", 0.0),
                filename=metadata.get("filename", ""),
                document_id=metadata.get("document_id", ""),
                title=metadata.get("title"),
                chunk_index=metadata.get("chunk_index", 0)
            )
            formatted_sources.append(formatted_source)
        
        return QueryResponse(
            question=query_request.question,
            answer=result.get("response", "No response generated"),
            sources=formatted_sources,
            confidence=result.get("confidence", 0.0),
            model_used=result.get("model_used", "unknown"),
            response_time_ms=response_time_ms
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Query processing failed: {str(e)}"
        )


@router.get("/query", response_model=QueryResponse)
async def query_documents_get(
    q: str = Query(..., description="Question to ask"),
    sources: bool = Query(True, description="Include sources"),
    max_sources: int = Query(3, ge=1, le=10, description="Max sources"),
    rag_pipeline: RAGPipeline = Depends(get_rag_pipeline)
) -> QueryResponse:
    """
    GET endpoint for simple document queries.
    Useful for testing and quick questions.
    """
    query_request = QueryRequest(
        question=q,
        include_sources=sources,
        max_sources=max_sources
    )
    
    return await query_documents(query_request, rag_pipeline)


@router.post("/conversation", response_model=QueryResponse)
async def conversational_query(
    conversation_request: ConversationRequest,
    rag_pipeline: RAGPipeline = Depends(get_rag_pipeline)
) -> QueryResponse:
    """
    Handle conversational queries with chat history context.
    Maintains conversation context for follow-up questions.
    """
    if not conversation_request.messages:
        raise HTTPException(
            status_code=422,
            detail="Conversation must contain at least one message"
        )
    
    # Get the latest user message
    latest_message = None
    for msg in reversed(conversation_request.messages):
        if msg.role == "user":
            latest_message = msg
            break
    
    if not latest_message:
        raise HTTPException(
            status_code=422,
            detail="No user message found in conversation"
        )
    
    # For now, use the latest question (future: incorporate chat history)
    query_request = QueryRequest(
        question=latest_message.content,
        include_sources=conversation_request.include_sources,
        max_sources=conversation_request.max_sources
    )
    
    return await query_documents(query_request, rag_pipeline)


@router.get("/stats", response_model=RAGStats)
async def get_rag_stats(
    rag_pipeline: RAGPipeline = Depends(get_rag_pipeline)
) -> RAGStats:
    """
    Get statistics about the RAG pipeline and vector index.
    Shows document count, model information, and performance metrics.
    """
    try:
        stats = rag_pipeline.get_index_stats()
        
        return RAGStats(
            total_chunks=stats.get("total_chunks", 0),
            estimated_documents=stats.get("estimated_documents", 0),
            index_type=stats.get("index_type", "unknown"),
            vector_store=stats.get("vector_store", "unknown"),
            embedding_model=stats.get("embedding_model", "unknown"),
            llm_model=stats.get("llm_model", "unknown")
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get RAG stats: {str(e)}"
        )


@router.get("/health")
async def rag_health_check(
    rag_pipeline: RAGPipeline = Depends(get_rag_pipeline)
) -> Dict[str, Any]:
    """
    Health check for RAG pipeline components.
    Verifies LLM, embeddings, and vector store availability.
    """
    health_status = {
        "status": "healthy",
        "components": {}
    }
    
    try:
        # Check if components are initialized
        health_status["components"]["llm"] = "available" if rag_pipeline.llm else "not_configured"
        health_status["components"]["embeddings"] = "available" if rag_pipeline.embed_model else "not_configured"
        health_status["components"]["vector_store"] = "available" if rag_pipeline.vector_store else "error"
        health_status["components"]["query_engine"] = "available" if rag_pipeline.query_engine else "error"
        
        # Check if any critical components are missing
        if not rag_pipeline.query_engine:
            health_status["status"] = "degraded"
            health_status["message"] = "Query engine not available"
        elif not rag_pipeline.llm:
            health_status["status"] = "limited"
            health_status["message"] = "OpenAI API key not configured"
        
        return health_status
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "components": {}
        }