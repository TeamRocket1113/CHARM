"""Application configuration, sourced entirely from environment variables.

Nothing here assumes localhost or a specific deployment host, so the same
image runs unmodified in a container on ECS Fargate / App Runner as it does
locally via docker-compose.
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration. All values are overridable via environment
    variables or a local .env file (see .env.example)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Core ---
    APP_NAME: str = "CHARM API"
    ENVIRONMENT: str = "development"  # development | staging | production

    # --- Database ---
    # Standard postgresql:// DSN, RDS-compatible (supports ?sslmode=require).
    DATABASE_URL: str = "postgresql://charm:charm@localhost:5432/charm"

    # --- Auth ---
    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # --- CORS ---
    # Comma-separated list of allowed origins, e.g.
    # "https://charm.vercel.app,https://charm-staging.vercel.app"
    CORS_ORIGINS: str = "http://localhost:5173"

    # --- ML ---
    ML_MODEL_PATH: str = "app/ml/suitability_model.pt"
    ML_SCALER_PATH: str = "app/ml/suitability_scaler.json"
    RETRAIN_BATCH_THRESHOLD: int = 10  # opted-in recipes needed to trigger a retrain

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor so env parsing only happens once per process."""
    return Settings()
