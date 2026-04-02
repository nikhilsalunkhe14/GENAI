"""
Core configuration and settings management.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application configuration with validated environment variables."""
    
    # API Settings
    APP_NAME: str = "IAC Impact Story Factory"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Server
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    
    # Database
    MONGODB_URI: str
    MONGODB_DB_NAME: str = "iac_stories"
    MONGODB_MAX_POOL_SIZE: int = 50
    MONGODB_MIN_POOL_SIZE: int = 10
    MONGODB_WAIT_QUEUE_TIMEOUT_MS: int = 10000
    
    # JWT & Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # OpenAI
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_TEMPERATURE: float = 0.7
    
    # CORS
    ALLOWED_ORIGINS: list = ["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3000/", "http://127.0.0.1:3000/"]
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        
    def validate_on_startup(self) -> bool:
        """Validate all required settings are present."""
        required_fields = [
            "MONGODB_URI",
            "SECRET_KEY",
            "OPENAI_API_KEY",
        ]
        for field in required_fields:
            if not getattr(self, field, None):
                raise ValueError(f"Missing required environment variable: {field}")
        return True


# Global settings instance
settings = Settings()