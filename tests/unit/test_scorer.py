"""Unit tests for the Scorer module.

Tests follow TDD methodology - written BEFORE implementation.
Based on scoring algorithm from ARCHITECTURE.md section 4.2.
"""

from src.core.models import BiasFlag, BiasSeverity, BiasType
from src.core.scorer import Scorer, calculate_score


class TestScoreCalculation:
    """Test the core scoring algorithm."""

    def test_perfect_score_with_no_flags(self) -> None:
        """Empty flag list should return perfect score of 100."""
        flags: list[BiasFlag] = []
        score = calculate_score(flags)
        assert score == 100

    def test_single_low_severity_flag(self) -> None:
        """Single LOW severity flag should deduct 3 points."""
        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.LOW,
                phrase="collaborative",
                position=(10, 23),
                explanation="Slightly feminine-coded term",
            )
        ]
        score = calculate_score(flags)
        assert score == 97  # 100 - 3

    def test_single_medium_severity_flag(self) -> None:
        """Single MEDIUM severity flag should deduct 8 points."""
        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.MEDIUM,
                phrase="rockstar",
                position=(25, 33),
                explanation="Masculine-coded term",
            )
        ]
        score = calculate_score(flags)
        assert score == 92  # 100 - 8

    def test_single_high_severity_flag(self) -> None:
        """Single HIGH severity flag should deduct 15 points."""
        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.HIGH,
                phrase="he must be",
                position=(50, 60),
                explanation="Gendered pronoun in requirements",
            )
        ]
        score = calculate_score(flags)
        assert score == 85  # 100 - 15

    def test_multiple_flags_cumulative_deduction(self) -> None:
        """Multiple flags should have cumulative deductions."""
        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.HIGH,
                phrase="he",
                position=(0, 2),
                explanation="Gendered pronoun",
            ),
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.MEDIUM,
                phrase="ninja",
                position=(10, 15),
                explanation="Masculine-coded term",
            ),
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.LOW,
                phrase="driven",
                position=(20, 26),
                explanation="Slightly masculine-coded",
            ),
        ]
        score = calculate_score(flags)
        assert score == 74  # 100 - 15 - 8 - 3

    def test_score_minimum_is_zero(self) -> None:
        """Score should never go below 0 even with many flags."""
        # Create enough flags to theoretically go negative
        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.HIGH,
                phrase=f"term{i}",
                position=(i * 10, i * 10 + 5),
                explanation="High severity bias",
            )
            for i in range(10)  # 10 * 15 = 150 points deduction
        ]
        score = calculate_score(flags)
        assert score == 0

    def test_score_maximum_is_100(self) -> None:
        """Score should never exceed 100."""
        flags: list[BiasFlag] = []
        score = calculate_score(flags)
        assert score <= 100

    def test_mixed_bias_types(self) -> None:
        """Score calculation should work with different bias types."""
        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.MEDIUM,
                phrase="rockstar",
                position=(0, 8),
                explanation="Masculine-coded",
            ),
            BiasFlag(
                bias_type=BiasType.AGE,
                severity=BiasSeverity.HIGH,
                phrase="young and energetic",
                position=(20, 39),
                explanation="Age discrimination",
            ),
            BiasFlag(
                bias_type=BiasType.ABILITY,
                severity=BiasSeverity.LOW,
                phrase="must lift",
                position=(50, 59),
                explanation="Physical requirement",
            ),
        ]
        score = calculate_score(flags)
        assert score == 74  # 100 - 8 - 15 - 3


class TestScorerClass:
    """Test the Scorer class interface."""

    def test_scorer_initialization(self) -> None:
        """Scorer should initialize without errors."""
        scorer = Scorer()
        assert scorer is not None

    def test_scorer_calculate_method(self) -> None:
        """Scorer.calculate() should work like calculate_score function."""
        scorer = Scorer()
        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.MEDIUM,
                phrase="ninja",
                position=(0, 5),
                explanation="Masculine-coded",
            )
        ]
        score = scorer.calculate(flags)
        assert score == 92

    def test_scorer_get_deduction_for_severity(self) -> None:
        """Scorer should expose deduction values for each severity."""
        scorer = Scorer()
        assert scorer.get_deduction(BiasSeverity.LOW) == 3
        assert scorer.get_deduction(BiasSeverity.MEDIUM) == 8
        assert scorer.get_deduction(BiasSeverity.HIGH) == 15


class TestScorerEdgeCases:
    """Edge case tests for scoring logic."""

    def test_exact_zero_score(self) -> None:
        """Test case that produces exactly 0 score."""
        # 7 HIGH severity flags = 7 * 15 = 105 deduction
        # But minimum is 0
        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.HIGH,
                phrase=f"term{i}",
                position=(i * 10, i * 10 + 5),
                explanation="High severity",
            )
            for i in range(7)
        ]
        score = calculate_score(flags)
        assert score == 0

    def test_one_point_above_zero(self) -> None:
        """Test boundary case just above zero."""
        # 6 HIGH + 1 LOW = 90 + 3 = 93 deduction -> score = 7
        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.HIGH,
                phrase=f"high{i}",
                position=(i * 10, i * 10 + 5),
                explanation="High severity",
            )
            for i in range(6)
        ]
        flags.append(
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.LOW,
                phrase="low",
                position=(60, 63),
                explanation="Low severity",
            )
        )
        score = calculate_score(flags)
        assert score == 7  # 100 - 90 - 3 = 7

    def test_flags_with_suggestions_do_not_affect_score(self) -> None:
        """Suggestions in flags should not change the score calculation."""
        flag_without_suggestion = BiasFlag(
            bias_type=BiasType.GENDER,
            severity=BiasSeverity.MEDIUM,
            phrase="ninja",
            position=(0, 5),
            explanation="Masculine-coded",
        )
        flag_with_suggestion = BiasFlag(
            bias_type=BiasType.GENDER,
            severity=BiasSeverity.MEDIUM,
            phrase="ninja",
            position=(0, 5),
            explanation="Masculine-coded",
            suggestion="skilled developer",
        )

        score1 = calculate_score([flag_without_suggestion])
        score2 = calculate_score([flag_with_suggestion])

        assert score1 == score2 == 92
