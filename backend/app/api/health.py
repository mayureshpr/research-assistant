"""
Health check endpoints for monitoring application status.
Provides basic health checks and system information.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from app.core.config import settings

router = APIRouter()


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    app_name: str
    version: str
    message: str


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Basic health check endpoint.
    Returns application status and version information.
    """
    return HealthResponse(
        status="healthy",
        app_name=settings.app_name,
        version=settings.app_version,
        message="Research Assistant API is running"
    )


@router.get("/health/ready")
async def readiness_check() -> dict[str, str]:
    """
    Readiness check for deployment orchestration.
    Verifies that all dependencies are available.
    """
    # In the future, we can add checks for:
    # - Database connectivity
    # - Vector store availability
    # - OpenAI API connectivity
    
    return {"status": "ready"}