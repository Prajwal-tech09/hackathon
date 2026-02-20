import os
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    GEMINI_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    GITHUB_TOKEN: str
    MAX_ITERATIONS: int = 5
    TIMEOUT_MINUTES: int = 30
    DOCKER_ENABLED: bool = True
    LOG_LEVEL: str = "INFO"
    DATABASE_URL: str = "sqlite:///./cicd_healing.db"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
