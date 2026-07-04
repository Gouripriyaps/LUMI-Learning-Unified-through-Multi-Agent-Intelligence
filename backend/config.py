"""
LUMI Configuration Module
Centralized settings management using pydantic-settings.
Loads from .env file and environment variables.
"""

import os
from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # --- Google AI ---
    GOOGLE_API_KEY: str = Field(
        default="",
        description="Google AI Studio / Gemini API key"
    )
    GEMINI_MODEL: str = Field(
        default="gemini-2.5-flash",
        description="Default Gemini model for agents"
    )

    # --- Database ---
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./lumi.db",
        description="SQLAlchemy async database URL"
    )

    # --- Server ---
    BACKEND_HOST: str = Field(default="0.0.0.0")
    BACKEND_PORT: int = Field(default=8000)
    FRONTEND_PORT: int = Field(default=8501)

    # --- Security ---
    MAX_INPUT_LENGTH: int = Field(
        default=10000,
        description="Maximum allowed user input length in characters"
    )
    MAX_FILE_SIZE_MB: int = Field(
        default=10,
        description="Maximum upload file size in megabytes"
    )
    ALLOWED_FILE_TYPES: str = Field(
        default="pdf,png,jpg,jpeg,txt,md",
        description="Comma-separated list of allowed upload file extensions"
    )

    # --- MCP Server Ports ---
    MCP_EDUCATIONAL_PORT: int = Field(default=5010)
    MCP_YOUTUBE_PORT: int = Field(default=5011)
    MCP_CALENDAR_PORT: int = Field(default=5012)
    MCP_DOCUMENT_PORT: int = Field(default=5013)

    # --- Logging ---
    LOG_LEVEL: str = Field(default="INFO")

    # --- Paths ---
    BASE_DIR: Path = Field(
        default_factory=lambda: Path(__file__).resolve().parent.parent
    )
    UPLOAD_DIR: Path | None = Field(default=None)
    DB_DIR: Path | None = Field(default=None)

    def model_post_init(self, __context) -> None:
        """Set derived paths after initialization."""
        if self.UPLOAD_DIR is None:
            self.UPLOAD_DIR = self.BASE_DIR / "uploads"
        if self.DB_DIR is None:
            self.DB_DIR = self.BASE_DIR / "data"

        # Ensure directories exist
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        self.DB_DIR.mkdir(parents=True, exist_ok=True)

    @property
    def allowed_extensions(self) -> set[str]:
        """Parse allowed file types into a set."""
        return {ext.strip().lower() for ext in self.ALLOWED_FILE_TYPES.split(",")}

    @property
    def max_file_size_bytes(self) -> int:
        """Convert MB to bytes."""
        return self.MAX_FILE_SIZE_MB * 1024 * 1024

    @property
    def sqlite_path(self) -> str:
        """Get the resolved SQLite database file path."""
        return str(self.DB_DIR / "lumi.db")

    @property
    def async_database_url(self) -> str:
        """Get the async database URL pointing to the data directory."""
        return f"sqlite+aiosqlite:///{self.sqlite_path}"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings singleton."""
    return Settings()
