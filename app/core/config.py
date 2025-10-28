from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    Uses pydantic-settings for type validation and environment loading.

    All fields automatically load from:
    1. Environment variables (e.g., export SECRET_KEY="...")
    2. .env file (if present)
    3. Default values (if neither exists)
    """

    # Database
    DATABASE_URL: str = "sqlite:///./events_app.db"

    # Security
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Application
    PROJECT_NAME: str = "Events Manager API"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Invitation tokens
    INVITE_TOKEN_EXPIRE_HOURS: int = 168  # 7 days

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True
    )


settings = Settings()
