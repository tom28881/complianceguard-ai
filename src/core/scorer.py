"""Scoring module for ComplianceGuard AI compliance detection.

Calculates overall compliance score based on detected issues.
Algorithm based on ARCHITECTURE.md section 7.
"""

from collections import defaultdict
from typing import Literal

from src.core.models import ComplianceIssue, Severity

# Deduction points per severity level
SEVERITY_WEIGHTS: dict[Severity, int] = {
    Severity.CRITICAL: 25,
    Severity.HIGH: 15,
    Severity.MEDIUM: 8,
    Severity.LOW: 3,
}

# Max possible deductions per category (prevents single category dominating)
MAX_CATEGORY_DEDUCTION: int = 30

# Score boundaries
_BASE_SCORE: int = 100
_MIN_SCORE: int = 0
_MAX_SCORE: int = 100


def calculate_score(issues: list[ComplianceIssue]) -> int:
    """Calculate compliance score from list of issues.

    Uses category-capped scoring: each category can deduct at most
    MAX_CATEGORY_DEDUCTION points, preventing a single category from
    dominating the score.

    Args:
        issues: List of ComplianceIssue instances detected in document.

    Returns:
        Integer score between 0-100, where 100 means no issues detected.
    """
    if not issues:
        return _BASE_SCORE

    # Group issues by category
    by_category: dict[str, list[ComplianceIssue]] = defaultdict(list)
    for issue in issues:
        by_category[issue.category].append(issue)

    # Calculate total deduction with category caps
    total_deduction = 0
    for category_issues in by_category.values():
        category_deduction = sum(
            SEVERITY_WEIGHTS[issue.severity] for issue in category_issues
        )
        # Cap deduction per category
        total_deduction += min(category_deduction, MAX_CATEGORY_DEDUCTION)

    score = _BASE_SCORE - total_deduction

    return max(_MIN_SCORE, min(_MAX_SCORE, score))


def score_to_grade(score: int) -> Literal["A", "B", "C", "D", "F"]:
    """Convert numeric score to letter grade.

    Args:
        score: Numeric score between 0-100.

    Returns:
        Letter grade: A (90+), B (80-89), C (70-79), D (60-69), F (<60).
    """
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


class ComplianceScorer:
    """Class-based interface for compliance score calculation.

    Provides both instance methods and access to scoring constants.
    """

    def __init__(self) -> None:
        """Initialize the ComplianceScorer."""
        pass

    def calculate(self, issues: list[ComplianceIssue]) -> int:
        """Calculate compliance score from issues.

        Args:
            issues: List of ComplianceIssue instances.

        Returns:
            Integer score between 0-100.
        """
        return calculate_score(issues)

    def grade(self, score: int) -> Literal["A", "B", "C", "D", "F"]:
        """Convert score to letter grade.

        Args:
            score: Numeric score between 0-100.

        Returns:
            Letter grade A-F.
        """
        return score_to_grade(score)

    def get_weight(self, severity: Severity) -> int:
        """Get deduction weight for a severity level.

        Args:
            severity: The Severity level.

        Returns:
            Number of points deducted for this severity.
        """
        return SEVERITY_WEIGHTS[severity]

    def generate_summary(self, issues: list[ComplianceIssue]) -> dict[str, int]:
        """Generate summary dict with issue counts by severity.

        Args:
            issues: List of ComplianceIssue instances.

        Returns:
            Dictionary with severity names as keys and counts as values.
        """
        summary: dict[str, int] = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
        }

        for issue in issues:
            severity_name = issue.severity.value
            summary[severity_name] += 1

        return summary
