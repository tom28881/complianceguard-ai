"""Protocol interfaces for ComplianceGuard AI detectors."""

from typing import Protocol, runtime_checkable

from src.core.models import ComplianceIssue


@runtime_checkable
class ComplianceDetector(Protocol):
    """Protocol interface for all compliance detectors.

    All detector implementations must implement this interface.
    This enables dependency injection and testability.
    """

    @property
    def category(self) -> str:
        """Return detector category (e.g., 'ai_disclosure', 'gdpr').

        Returns:
            Category name as string identifier.
        """
        ...

    def detect(self, text: str) -> list[ComplianceIssue]:
        """Analyze text and return list of compliance issues.

        Args:
            text: Document text to analyze.

        Returns:
            List of ComplianceIssue objects for any violations found.
        """
        ...
