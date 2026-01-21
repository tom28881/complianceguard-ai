"""Scoring module for FairHire AI bias detection.

Calculates overall bias score based on detected flags.
Algorithm based on ARCHITECTURE.md section 4.2.
"""

from src.core.models import BiasFlag, BiasSeverity  # noqa: I001


# Deduction points per severity level
_SEVERITY_DEDUCTIONS: dict[BiasSeverity, int] = {
    BiasSeverity.LOW: 3,
    BiasSeverity.MEDIUM: 8,
    BiasSeverity.HIGH: 15,
}

# Score boundaries
_BASE_SCORE: int = 100
_MIN_SCORE: int = 0
_MAX_SCORE: int = 100


def calculate_score(flags: list[BiasFlag]) -> int:
    """Calculate bias score from list of flags.

    Args:
        flags: List of BiasFlag instances detected in text.

    Returns:
        Integer score between 0-100, where 100 means no bias detected.
    """
    if not flags:
        return _BASE_SCORE

    total_deduction = sum(
        _SEVERITY_DEDUCTIONS[flag.severity] for flag in flags
    )

    score = _BASE_SCORE - total_deduction

    return max(_MIN_SCORE, min(_MAX_SCORE, score))


class Scorer:
    """Class-based interface for bias score calculation.

    Provides both instance method and access to deduction values.
    """

    def __init__(self) -> None:
        """Initialize the Scorer."""
        pass

    def calculate(self, flags: list[BiasFlag]) -> int:
        """Calculate bias score from flags.

        Args:
            flags: List of BiasFlag instances.

        Returns:
            Integer score between 0-100.
        """
        return calculate_score(flags)

    def get_deduction(self, severity: BiasSeverity) -> int:
        """Get deduction points for a severity level.

        Args:
            severity: The BiasSeverity level.

        Returns:
            Number of points deducted for this severity.
        """
        return _SEVERITY_DEDUCTIONS[severity]
