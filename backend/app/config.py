from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    DATABASE_URL: str = "postgresql://postgres:postgres@db:5432/logistics_db"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

