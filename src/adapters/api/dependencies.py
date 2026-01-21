"""Dependency injection for FastAPI application.

ComplianceGuard AI - Compliance Scanner API Dependencies.
"""

import logging
from functools import lru_cache

from src.adapters.parsers.file_parser import FileParser
from src.core.analyzer import ComplianceAnalyzer, create_default_analyzer

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_analyzer() -> ComplianceAnalyzer:
    """Create and cache ComplianceAnalyzer instance.

    Uses lru_cache to ensure single instance across requests.

    Returns:
        Configured ComplianceAnalyzer with all detectors.
    """
    logger.info("Creating ComplianceAnalyzer with default detectors")
    return create_default_analyzer()


@lru_cache(maxsize=1)
def get_file_parser() -> FileParser:
    """Create and cache FileParser instance.

    Uses lru_cache to ensure single instance across requests.

    Returns:
        Configured FileParser for .txt, .pdf, .docx files.
    """
    logger.info("Creating FileParser instance")
    return FileParser()
