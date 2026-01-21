"""Unit tests for ComplianceGuard AI scorer module.

Tests written BEFORE implementation (TDD).
Based on scoring algorithm from ARCHITECTURE.md section 7.
"""

from src.core.models import ComplianceIssue, Severity
from src.core.scorer import (
    MAX_CATEGORY_DEDUCTION,
    SEVERITY_WEIGHTS,
    ComplianceScorer,
    calculate_score,
    score_to_grade,
)


class TestSeverityWeights:
    """Test severity weight constants."""

    def test_critical_weight_is_25(self) -> None:
        """Critical severity should deduct 25 points."""
        assert SEVERITY_WEIGHTS[Severity.CRITICAL] == 25

    def test_high_weight_is_15(self) -> None:
        """High severity should deduct 15 points."""
        assert SEVERITY_WEIGHTS[Severity.HIGH] == 15

    def test_medium_weight_is_8(self) -> None:
        """Medium severity should deduct 8 points."""
        assert SEVERITY_WEIGHTS[Severity.MEDIUM] == 8

    def test_low_weight_is_3(self) -> None:
        """Low severity should deduct 3 points."""
        assert SEVERITY_WEIGHTS[Severity.LOW] == 3


class TestMaxCategoryDeduction:
    """Test category cap constant."""

    def test_max_category_deduction_is_30(self) -> None:
        """Max deduction per category should be 30 points."""
        assert MAX_CATEGORY_DEDUCTION == 30


class TestCalculateScore:
    """Test the core scoring algorithm."""

    def test_perfect_score_with_no_issues(self) -> None:
        """Empty issue list should return perfect score of 100."""
        issues: list[ComplianceIssue] = []
        score = calculate_score(issues)
        assert score == 100

    def test_single_low_severity_issue(self) -> None:
        """Single LOW severity issue should deduct 3 points."""
        issues = [
            ComplianceIssue(
                category="ai_disclosure",
                severity=Severity.LOW,
                issue="Minor disclosure gap",
                suggestion="Add disclosure",
            )
        ]
        score = calculate_score(issues)
        assert score == 97  # 100 - 3

    def test_single_medium_severity_issue(self) -> None:
        """Single MEDIUM severity issue should deduct 8 points."""
        issues = [
            ComplianceIssue(
                category="gdpr",
                severity=Severity.MEDIUM,
                issue="Data processing unclear",
                suggestion="Clarify data processing",
            )
        ]
        score = calculate_score(issues)
        assert score == 92  # 100 - 8

    def test_single_high_severity_issue(self) -> None:
        """Single HIGH severity issue should deduct 15 points."""
        issues = [
            ComplianceIssue(
                category="privacy_policy",
                severity=Severity.HIGH,
                issue="Missing data collection section",
                suggestion="Add data collection section",
            )
        ]
        score = calculate_score(issues)
        assert score == 85  # 100 - 15

    def test_single_critical_severity_issue(self) -> None:
        """Single CRITICAL severity issue should deduct 25 points."""
        issues = [
            ComplianceIssue(
                category="ai_disclosure",
                severity=Severity.CRITICAL,
                issue="No human review option for AI decisions",
                suggestion="Add human review option",
            )
        ]
        score = calculate_score(issues)
        assert score == 75  # 100 - 25

    def test_multiple_issues_same_category(self) -> None:
        """Multiple issues in same category should have cumulative deductions."""
        issues = [
            ComplianceIssue(
                category="gdpr",
                severity=Severity.HIGH,
                issue="Issue 1",
                suggestion="Fix 1",
            ),
            ComplianceIssue(
                category="gdpr",
                severity=Severity.MEDIUM,
                issue="Issue 2",
                suggestion="Fix 2",
            ),
        ]
        score = calculate_score(issues)
        assert score == 77  # 100 - 15 - 8 = 77

    def test_category_cap_applies(self) -> None:
        """Single category should not deduct more than MAX_CATEGORY_DEDUCTION."""
        # 3 critical issues = 75 points, but capped at 30
        issues = [
            ComplianceIssue(
                category="ai_disclosure",
                severity=Severity.CRITICAL,
                issue=f"Critical issue {i}",
                suggestion=f"Fix {i}",
            )
            for i in range(3)
        ]
        score = calculate_score(issues)
        assert score == 70  # 100 - 30 (capped)

    def test_multiple_categories_independent(self) -> None:
        """Issues from different categories should deduct independently."""
        issues = [
            ComplianceIssue(
                category="ai_disclosure",
                severity=Severity.HIGH,
                issue="AI issue",
                suggestion="Fix AI",
            ),
            ComplianceIssue(
                category="gdpr",
                severity=Severity.MEDIUM,
                issue="GDPR issue",
                suggestion="Fix GDPR",
            ),
            ComplianceIssue(
                category="cookie_compliance",
                severity=Severity.LOW,
                issue="Cookie issue",
                suggestion="Fix cookie",
            ),
        ]
        score = calculate_score(issues)
        # 100 - 15 (ai) - 8 (gdpr) - 3 (cookie) = 74
        assert score == 74

    def test_multiple_categories_each_capped(self) -> None:
        """Each category should be capped independently."""
        issues = [
            # AI category: 2 critical = 50, capped at 30
            ComplianceIssue(
                category="ai_disclosure",
                severity=Severity.CRITICAL,
                issue="AI critical 1",
                suggestion="Fix",
            ),
            ComplianceIssue(
                category="ai_disclosure",
                severity=Severity.CRITICAL,
                issue="AI critical 2",
                suggestion="Fix",
            ),
            # GDPR category: 2 critical = 50, capped at 30
            ComplianceIssue(
                category="gdpr",
                severity=Severity.CRITICAL,
                issue="GDPR critical 1",
                suggestion="Fix",
            ),
            ComplianceIssue(
                category="gdpr",
                severity=Severity.CRITICAL,
                issue="GDPR critical 2",
                suggestion="Fix",
            ),
        ]
        score = calculate_score(issues)
        # 100 - 30 (ai capped) - 30 (gdpr capped) = 40
        assert score == 40

    def test_score_minimum_is_zero(self) -> None:
        """Score should never go below 0."""
        # 4 categories * 30 cap = 120 deduction, but min is 0
        issues = []
        categories = ["ai_disclosure", "gdpr", "privacy_policy", "cookie_compliance"]
        for cat in categories:
            for i in range(2):
                issues.append(
                    ComplianceIssue(
                        category=cat,
                        severity=Severity.CRITICAL,
                        issue=f"{cat} critical {i}",
                        suggestion="Fix",
                    )
                )
        score = calculate_score(issues)
        assert score == 0  # 100 - 4*30 = -20, clamped to 0

    def test_score_maximum_is_100(self) -> None:
        """Score should never exceed 100."""
        issues: list[ComplianceIssue] = []
        score = calculate_score(issues)
        assert score <= 100


class TestScoreToGrade:
    """Test grade calculation from score."""

    def test_grade_a_for_90_plus(self) -> None:
        """Scores 90-100 should get grade A."""
        assert score_to_grade(90) == "A"
        assert score_to_grade(95) == "A"
        assert score_to_grade(100) == "A"

    def test_grade_b_for_80_to_89(self) -> None:
        """Scores 80-89 should get grade B."""
        assert score_to_grade(80) == "B"
        assert score_to_grade(85) == "B"
        assert score_to_grade(89) == "B"

    def test_grade_c_for_70_to_79(self) -> None:
        """Scores 70-79 should get grade C."""
        assert score_to_grade(70) == "C"
        assert score_to_grade(75) == "C"
        assert score_to_grade(79) == "C"

    def test_grade_d_for_60_to_69(self) -> None:
        """Scores 60-69 should get grade D."""
        assert score_to_grade(60) == "D"
        assert score_to_grade(65) == "D"
        assert score_to_grade(69) == "D"

    def test_grade_f_for_below_60(self) -> None:
        """Scores below 60 should get grade F."""
        assert score_to_grade(59) == "F"
        assert score_to_grade(30) == "F"
        assert score_to_grade(0) == "F"


class TestComplianceScorerClass:
    """Test the ComplianceScorer class interface."""

    def test_scorer_initialization(self) -> None:
        """Scorer should initialize without errors."""
        scorer = ComplianceScorer()
        assert scorer is not None

    def test_scorer_calculate_method(self) -> None:
        """Scorer.calculate() should work like calculate_score function."""
        scorer = ComplianceScorer()
        issues = [
            ComplianceIssue(
                category="gdpr",
                severity=Severity.MEDIUM,
                issue="GDPR issue",
                suggestion="Fix it",
            )
        ]
        score = scorer.calculate(issues)
        assert score == 92

    def test_scorer_grade_method(self) -> None:
        """Scorer.grade() should work like score_to_grade function."""
        scorer = ComplianceScorer()
        assert scorer.grade(95) == "A"
        assert scorer.grade(50) == "F"

    def test_scorer_get_weight_for_severity(self) -> None:
        """Scorer should expose weight values for each severity."""
        scorer = ComplianceScorer()
        assert scorer.get_weight(Severity.CRITICAL) == 25
        assert scorer.get_weight(Severity.HIGH) == 15
        assert scorer.get_weight(Severity.MEDIUM) == 8
        assert scorer.get_weight(Severity.LOW) == 3

    def test_scorer_generate_summary(self) -> None:
        """Scorer should generate summary dict with issue counts."""
        scorer = ComplianceScorer()
        issues = [
            ComplianceIssue(
                category="ai_disclosure",
                severity=Severity.CRITICAL,
                issue="Critical 1",
                suggestion="Fix",
            ),
            ComplianceIssue(
                category="gdpr",
                severity=Severity.HIGH,
                issue="High 1",
                suggestion="Fix",
            ),
            ComplianceIssue(
                category="gdpr",
                severity=Severity.HIGH,
                issue="High 2",
                suggestion="Fix",
            ),
            ComplianceIssue(
                category="privacy_policy",
                severity=Severity.MEDIUM,
                issue="Medium 1",
                suggestion="Fix",
            ),
            ComplianceIssue(
                category="cookie_compliance",
                severity=Severity.LOW,
                issue="Low 1",
                suggestion="Fix",
            ),
        ]
        summary = scorer.generate_summary(issues)
        assert summary == {"critical": 1, "high": 2, "medium": 1, "low": 1}


class TestEdgeCases:
    """Edge case tests for scoring logic."""

    def test_text_match_does_not_affect_score(self) -> None:
        """text_match field should not affect score calculation."""
        issue_without_match = ComplianceIssue(
            category="gdpr",
            severity=Severity.HIGH,
            issue="Issue",
            suggestion="Fix",
        )
        issue_with_match = ComplianceIssue(
            category="gdpr",
            severity=Severity.HIGH,
            issue="Issue",
            text_match="some matched text",
            suggestion="Fix",
        )
        score1 = calculate_score([issue_without_match])
        score2 = calculate_score([issue_with_match])
        assert score1 == score2 == 85

    def test_line_number_does_not_affect_score(self) -> None:
        """line_number field should not affect score calculation."""
        issue_without_line = ComplianceIssue(
            category="gdpr",
            severity=Severity.MEDIUM,
            issue="Issue",
            suggestion="Fix",
        )
        issue_with_line = ComplianceIssue(
            category="gdpr",
            severity=Severity.MEDIUM,
            issue="Issue",
            line_number=42,
            suggestion="Fix",
        )
        score1 = calculate_score([issue_without_line])
        score2 = calculate_score([issue_with_line])
        assert score1 == score2 == 92

    def test_boundary_at_exactly_30_deduction(self) -> None:
        """Test when deduction is exactly at the cap."""
        # 2 high = 30, exactly at cap
        issues = [
            ComplianceIssue(
                category="ai_disclosure",
                severity=Severity.HIGH,
                issue=f"High {i}",
                suggestion="Fix",
            )
            for i in range(2)
        ]
        score = calculate_score(issues)
        assert score == 70  # 100 - 30

    def test_boundary_just_under_30_deduction(self) -> None:
        """Test when deduction is just under the cap."""
        # 1 high (15) + 1 medium (8) + 1 low (3) = 26, under cap
        issues = [
            ComplianceIssue(
                category="ai_disclosure",
                severity=Severity.HIGH,
                issue="High",
                suggestion="Fix",
            ),
            ComplianceIssue(
                category="ai_disclosure",
                severity=Severity.MEDIUM,
                issue="Medium",
                suggestion="Fix",
            ),
            ComplianceIssue(
                category="ai_disclosure",
                severity=Severity.LOW,
                issue="Low",
                suggestion="Fix",
            ),
        ]
        score = calculate_score(issues)
        assert score == 74  # 100 - 26 (not capped)
