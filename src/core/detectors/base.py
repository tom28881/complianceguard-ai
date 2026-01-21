"""Abstract base class for bias detectors."""

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

from src.core.models import DetectorResult


@runtime_checkable
class BiasDetector(Protocol):
    """Protocol defining the interface for all bias detectors."""

    @property
    def detector_type(self) -> str:
        """Return the detector type identifier (e.g., 'gender', 'age')."""
        ...

    def detect(self, text: str) -> DetectorResult:
        """
        Analyze text and return detected bias flags.

        Args:
            text: The job description or text to analyze.

        Returns:
            DetectorResult containing list of BiasFlags and metadata.
        """
        ...


class BaseBiasDetector(ABC):
    """Abstract base class providing common functionality for detectors."""

    @property
    @abstractmethod
    def detector_type(self) -> str:
        """Return the detector type identifier."""
        ...

    @abstractmethod
    def detect(self, text: str) -> DetectorResult:
        """Analyze text and return detected bias flags."""
        ...

    def _normalize_text(self, text: str) -> str:
        """Normalize text for analysis (lowercase, strip whitespace)."""
        return text.strip()
