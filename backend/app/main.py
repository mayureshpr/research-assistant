"""
Main FastAPI application for the Research Assistant API.
Handles application startup, middleware, and route registration.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import settings
from app.api import health, documents, search, query


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.
    Sets up middleware, routes, and startup/shutdown events.
    """
    
    # Create FastAPI app instance
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="A multi-modal RAG research assistant for document analysis and querying",
        debug=settings.debug,
    )
    
    # Add CORS middleware for frontend communication
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Add trusted host middleware for security
    app.add_middleware(
        TrustedHostMiddleware, 
        allowed_hosts=["localhost", "127.0.0.1", "[::1]"]
    )
    
    # Include API routes
    app.include_router(health.router, prefix="/api/v1", tags=["health"])
    app.include_router(documents.router, prefix="/api/v1/documents", tags=["documents"])
    app.include_router(search.router, prefix="/api/v1", tags=["search"])
    app.include_router(query.router, prefix="/api/v1", tags=["query"])
    
    @app.on_event("startup")
    async def startup_event():
        """Initialize application resources on startup."""
        print(f"Starting {settings.app_name} v{settings.app_version}")
        
        # Create upload directory if it doesn't exist
        import os
        os.makedirs(settings.upload_dir, exist_ok=True)
        os.makedirs(settings.vector_store_dir, exist_ok=True)
        
    @app.on_event("shutdown") 
    async def shutdown_event():
        """Clean up resources on shutdown."""
        print("Shutting down Research Assistant API")
    
    return app


# Create app instance
app = create_app()