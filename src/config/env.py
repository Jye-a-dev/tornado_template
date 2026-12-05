import sys
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


class EnvConfig(BaseSettings):
    """Validated application environment configuration."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    APP_ENV: Literal["development", "staging", "production", "test"] = "development"
    APP_DEBUG: bool = True
    PORT: int = Field(default=3000, ge=1, le=65535)
    APP_URL: str = "http://localhost:3000"
    API_PREFIX: str = "/api"
    SWAGGER_PATH: str = "/docs"
    CORS_ORIGIN: str = "*"
    RATE_LIMIT_PER_MINUTE: int = Field(default=120, ge=1)
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"


def load_env() -> EnvConfig:
    """Load and validate environment variables, exiting on failure."""
    try:
        return EnvConfig()
    except ValidationError as exc:
        print(f"[FATAL] Invalid environment configuration:\n{exc}", file=sys.stderr)
        sys.exit(1)


env: EnvConfig = load_env()
