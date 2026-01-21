"""Configuration management - loads settings from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment."""

    # Paths
    data_dir: str = os.getenv("FAIRHIRE_DATA_DIR", "data")
    wordlists_dir: str = os.getenv("FAIRHIRE_WORDLISTS_DIR", "data/wordlists")

    # Limits
    max_text_length: int = int(os.getenv("FAIRHIRE_MAX_TEXT_LENGTH", "50000"))

    # Scoring
    high_severity_penalty: int = int(os.getenv("FAIRHIRE_HIGH_PENALTY", "15"))
    medium_severity_penalty: int = int(os.getenv("FAIRHIRE_MEDIUM_PENALTY", "8"))
    low_severity_penalty: int = int(os.getenv("FAIRHIRE_LOW_PENALTY", "3"))

    # API
    api_host: str = os.getenv("FAIRHIRE_API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("FAIRHIRE_API_PORT", "8000"))


def get_settings() -> Settings:
    """Factory function to get settings instance."""
    return Settings()
