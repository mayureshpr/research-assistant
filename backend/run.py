"""
Development server startup script for the Research Assistant API.
Runs the FastAPI application with uvicorn server.
"""

import uvicorn
from app.core.config import settings

if __name__ == "__main__":
    # Run development server with auto-reload
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        log_level="info"
    )