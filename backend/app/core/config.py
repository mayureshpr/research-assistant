"""
Configuration management for the Research Assistant API.
Handles environment variables and application settings.
"""

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Configuration
    app_name: str = Field(default="Research Assistant API", description="Application name")
    app_version: str = Field(default="0.1.0", description="Application version")
    debug: bool = Field(default=False, description="Debug mode")
    
    # Server Configuration  
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    
    # OpenAI Configuration
    openai_api_key: str = Field(default="", description="OpenAI API key for embeddings")
    
    # Storage Configuration
    upload_dir: str = Field(default="./uploads", description="Directory for uploaded files")
    vector_store_dir: str = Field(default="./vector_store", description="Directory for vector store persistence")
    
    # Database Configuration
    database_url: str = Field(default="sqlite:///./research_assistant.db", description="Database connection URL")
    
    # CORS Configuration  
    allowed_origins_str: str = Field(default="http://localhost:3000", description="Comma-separated CORS origins")
    
    @property
    def allowed_origins(self) -> list[str]:
        """Parse comma-separated CORS origins."""
        return [origin.strip() for origin in self.allowed_origins_str.split(',') if origin.strip()]
    
    class Config:
        env_file = "/Users/mbakshi/Documents/projects/pets/research-assistant/.env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()