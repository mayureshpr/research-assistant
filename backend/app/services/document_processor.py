"""
Document processing service for extracting text from uploaded files.
Handles PDF and Word document parsing with metadata extraction.
"""

import os
import uuid
from pathlib import Path
from typing import Tuple
import asyncio

import pdfplumber
from docx import Document as DocxDocument
from fastapi import UploadFile, HTTPException

from app.core.config import settings
from app.models.document import DocumentType, DocumentMetadata
from app.services.vector_store import VectorStore


class DocumentProcessor:
    """Service for processing uploaded documents and extracting text content."""
    
    def __init__(self):
        """Initialize document processor with upload directory and vector store."""
        self.upload_dir = Path(settings.upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.vector_store = VectorStore()
    
    async def save_uploaded_file(self, file: UploadFile) -> Tuple[str, str]:
        """
        Save uploaded file to local storage.
        Returns tuple of (file_id, file_path).
        """
        # Generate unique file ID
        file_id = str(uuid.uuid4())
        
        # Get file extension from original filename
        file_extension = Path(file.filename).suffix.lower()
        
        # Create unique filename to prevent conflicts
        filename = f"{file_id}{file_extension}"
        file_path = self.upload_dir / filename
        
        try:
            # Save file contents
            contents = await file.read()
            with open(file_path, "wb") as f:
                f.write(contents)
                
            return file_id, str(file_path)
            
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to save file: {str(e)}"
            )
    
    def extract_text_from_pdf(self, file_path: str) -> Tuple[str, DocumentMetadata]:
        """
        Extract text content from PDF file using pdfplumber for better accuracy.
        Returns extracted text and metadata.
        """
        try:
            text_content = []
            metadata = DocumentMetadata()
            
            with pdfplumber.open(file_path) as pdf:
                # Extract basic metadata
                if pdf.metadata:
                    metadata.title = pdf.metadata.get('Title')
                    metadata.author = pdf.metadata.get('Author') 
                    metadata.subject = pdf.metadata.get('Subject')
                
                # Extract text from each page
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(page_text)
                
                # Calculate additional metadata
                full_text = "\n\n".join(text_content)
                metadata.word_count = len(full_text.split())
                
            return full_text, metadata
            
        except Exception as e:
            raise HTTPException(
                status_code=422,
                detail=f"Failed to process PDF: {str(e)}"
            )
    
    def extract_text_from_docx(self, file_path: str) -> Tuple[str, DocumentMetadata]:
        """
        Extract text content from Word document.
        Returns extracted text and metadata.
        """
        try:
            doc = DocxDocument(file_path)
            
            # Extract text from paragraphs
            text_content = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text)
            
            # Extract basic metadata
            metadata = DocumentMetadata()
            if hasattr(doc.core_properties, 'title'):
                metadata.title = doc.core_properties.title
            if hasattr(doc.core_properties, 'author'):
                metadata.author = doc.core_properties.author
            if hasattr(doc.core_properties, 'subject'):
                metadata.subject = doc.core_properties.subject
            
            # Calculate word count
            full_text = "\n\n".join(text_content)
            metadata.word_count = len(full_text.split())
            
            return full_text, metadata
            
        except Exception as e:
            raise HTTPException(
                status_code=422,
                detail=f"Failed to process Word document: {str(e)}"
            )
    
    async def process_document(self, file_path: str, file_type: DocumentType) -> Tuple[str, DocumentMetadata]:
        """
        Process document based on its type and extract text content.
        Returns extracted text and metadata.
        """
        if file_type == DocumentType.PDF:
            # Run PDF processing in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None, self.extract_text_from_pdf, file_path
            )
        elif file_type in [DocumentType.DOCX, DocumentType.DOC]:
            # Run Word processing in thread pool
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None, self.extract_text_from_docx, file_path
            )
        else:
            raise HTTPException(
                status_code=422,
                detail=f"Unsupported file type: {file_type}"
            )
    
    async def add_document_to_vector_store(
        self, 
        document_id: str, 
        text_content: str, 
        metadata: DocumentMetadata, 
        filename: str
    ) -> int:
        """
        Add processed document to vector store for semantic search.
        Returns the number of chunks created.
        """
        # Prepare metadata for vector store
        vector_metadata = {
            "filename": filename,
            "title": metadata.title or filename,
            "author": metadata.author,
            "word_count": metadata.word_count,
            "language": metadata.language or "en"
        }
        
        # Add to vector store in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        chunk_count = await loop.run_in_executor(
            None, 
            self.vector_store.add_document,
            document_id,
            text_content,
            vector_metadata
        )
        
        return chunk_count
    
    def cleanup_file(self, file_path: str) -> None:
        """Remove processed file from storage if needed."""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception:
            # Log error but don't fail the request
            pass