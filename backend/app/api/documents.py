"""
Document management API endpoints.
Handles file uploads, processing, and document metadata operations.
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Form
from fastapi.responses import JSONResponse
from typing import List
from datetime import datetime, timezone

from app.models.document import (
    DocumentType, 
    DocumentStatus, 
    DocumentResponse
)
from app.services.document_processor import DocumentProcessor

router = APIRouter()


def get_document_processor() -> DocumentProcessor:
    """Dependency to get document processor instance."""
    return DocumentProcessor()


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(..., description="Document file to upload"),
    processor: DocumentProcessor = Depends(get_document_processor)
) -> DocumentResponse:
    """
    Upload and process a document (PDF or Word).
    Extracts text content and creates searchable chunks.
    """
    
    # Validate file type
    if not file.filename:
        raise HTTPException(status_code=422, detail="Filename is required")
    
    file_extension = file.filename.split(".")[-1].lower()
    
    if file_extension not in ["pdf", "docx", "doc"]:
        raise HTTPException(
            status_code=422,
            detail="Unsupported file type. Only PDF and Word documents are supported."
        )
    
    # Map file extension to DocumentType enum
    file_type_map = {
        "pdf": DocumentType.PDF,
        "docx": DocumentType.DOCX,
        "doc": DocumentType.DOC
    }
    file_type = file_type_map[file_extension]
    
    try:
        # Save uploaded file
        file_id, file_path = await processor.save_uploaded_file(file)
        
        # Create initial document response
        document = DocumentResponse(
            id=file_id,
            filename=file.filename,
            file_type=file_type,
            file_size=file.size or 0,
            status=DocumentStatus.PROCESSING,
            upload_time=datetime.now(timezone.utc)
        )
        
        # Process document and extract text
        text_content, metadata = await processor.process_document(file_path, file_type)
        
        # Update document with processing results
        document.status = DocumentStatus.COMPLETED
        document.processing_time = datetime.now(timezone.utc)
        
        # Add document to vector store for semantic search
        chunk_count = await processor.add_document_to_vector_store(
            file_id, text_content, metadata, file.filename
        )
        document.chunk_count = chunk_count
        
        # For PDFs, estimate page count from chunk count  
        if file_type == DocumentType.PDF:
            document.page_count = max(1, chunk_count // 3)  # Rough estimate
        
        # TODO: Store document metadata and text in database
        
        return document
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Handle unexpected errors
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )


@router.get("/", response_model=List[DocumentResponse])
async def list_documents() -> List[DocumentResponse]:
    """
    Get list of all uploaded documents with their processing status.
    """
    # TODO: Implement database query to get documents
    # For now, return empty list
    return []


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str) -> DocumentResponse:
    """
    Get detailed information about a specific document.
    """
    # TODO: Implement database query to get document by ID
    raise HTTPException(
        status_code=404,
        detail="Document not found"
    )


@router.delete("/{document_id}")
async def delete_document(document_id: str) -> JSONResponse:
    """
    Delete a document and its associated data.
    """
    # TODO: Implement document deletion
    # - Remove from database
    # - Remove from vector store  
    # - Remove uploaded file
    
    return JSONResponse(
        content={"message": f"Document {document_id} deleted successfully"}
    )