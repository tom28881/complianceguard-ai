"""Configuration management - loads settings from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment."""

    # Paths
    data_dir: str = os.getenv("CG_DATA_DIR", "data")
    rules_dir: str = os.getenv("CG_RULES_DIR", "data/compliance_rules")

    # Limits
    max_text_length: int = int(os.getenv("CG_MAX_TEXT_LENGTH", "100000"))
    max_file_size_mb: int = int(os.getenv("CG_MAX_FILE_SIZE_MB", "10"))

    # API
    api_host: str = os.getenv("CG_API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("CG_API_PORT", "8000"))
    debug: bool = os.getenv("CG_DEBUG", "false").lower() == "true"

    # Rate limiting
    rate_limit_per_minute: int = int(os.getenv("CG_RATE_LIMIT", "60"))

    # Allowed file extensions for upload
    allowed_extensions: tuple[str, ...] = (".txt", ".pdf", ".docx")


def get_settings() -> Settings:
    """Factory function to get settings instance."""
    return Settings()
