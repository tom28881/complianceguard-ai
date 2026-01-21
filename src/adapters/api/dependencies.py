"""Dependency injection for FastAPI application."""

import logging
from functools import lru_cache
from pathlib import Path

from src.config import get_settings
from src.core.analyzer import BiasAnalyzer
from src.core.detectors import (
    AbilityBiasDetector,
    AgeBiasDetector,
    GenderBiasDetector,
)

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_analyzer() -> BiasAnalyzer:
    """Create and cache BiasAnalyzer instance.

    Uses LRU cache to ensure only one analyzer is created
    (singleton pattern without global state).

    Returns:
        Configured BiasAnalyzer with all detectors.
    """
    settings = get_settings()
    wordlists_dir = Path(settings.wordlists_dir)

    logger.info("Initializing BiasAnalyzer with wordlists from: %s", wordlists_dir)

    # Initialize all detectors with specific wordlist paths
    detectors = [
        GenderBiasDetector(wordlist_path=wordlists_dir / "gender_coded.json"),
        AgeBiasDetector(wordlist_path=wordlists_dir / "age_coded.json"),
        AbilityBiasDetector(wordlist_path=wordlists_dir / "ability_coded.json"),
    ]

    analyzer = BiasAnalyzer(detectors=detectors)

    logger.info(
        "BiasAnalyzer ready with %d detectors: %s",
        len(detectors),
        [d.detector_type for d in detectors],
    )

    return analyzer
