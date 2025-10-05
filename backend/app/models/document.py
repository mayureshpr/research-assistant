"""
Document model for tracking uploaded files and their metadata.
Stores information about processed documents in the system.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum


class DocumentType(str, Enum):
    """Supported document types for processing."""
    PDF = "pdf"
    DOCX = "docx" 
    DOC = "doc"


class DocumentStatus(str, Enum):
    """Processing status of documents."""
    UPLOADING = "uploading"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentCreate(BaseModel):
    """Schema for creating a new document."""
    filename: str = Field(..., description="Original filename")
    file_type: DocumentType = Field(..., description="Document type")
    file_size: int = Field(..., description="File size in bytes")


class DocumentResponse(BaseModel):
    """Schema for document API responses."""
    id: str = Field(..., description="Unique document identifier")
    filename: str = Field(..., description="Original filename")
    file_type: DocumentType = Field(..., description="Document type")
    file_size: int = Field(..., description="File size in bytes")
    status: DocumentStatus = Field(..., description="Processing status")
    upload_time: datetime = Field(..., description="Upload timestamp")
    processing_time: Optional[datetime] = Field(None, description="Processing completion time")
    page_count: Optional[int] = Field(None, description="Number of pages processed")
    chunk_count: Optional[int] = Field(None, description="Number of text chunks created")
    error_message: Optional[str] = Field(None, description="Error message if processing failed")


class DocumentMetadata(BaseModel):
    """Extended metadata for document analysis."""
    title: Optional[str] = Field(None, description="Document title")
    author: Optional[str] = Field(None, description="Document author")
    subject: Optional[str] = Field(None, description="Document subject")
    keywords: list[str] = Field(default_factory=list, description="Extracted keywords")
    language: Optional[str] = Field(None, description="Detected language")
    word_count: Optional[int] = Field(None, description="Total word count")