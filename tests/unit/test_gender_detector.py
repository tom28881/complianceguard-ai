"""Unit tests for GenderBiasDetector."""

import pytest

from src.core.detectors.gender import GenderBiasDetector
from src.core.models import BiasSeverity, BiasType


class TestGenderBiasDetector:
    """Tests for GenderBiasDetector."""

    @pytest.fixture
    def detector(self) -> GenderBiasDetector:
        """Create detector instance for testing."""
        return GenderBiasDetector()

    def test_detector_type(self, detector: GenderBiasDetector) -> None:
        """Test detector returns correct type identifier."""
        assert detector.detector_type == "gender"

    def test_no_bias_in_neutral_text(self, detector: GenderBiasDetector) -> None:
        """Test no flags for neutral text."""
        text = "We are looking for a skilled software engineer to join our team."
        result = detector.detect(text)
        assert len(result.flags) == 0
        assert result.confidence >= 0.8

    def test_detects_rockstar(self, detector: GenderBiasDetector) -> None:
        """Test detection of 'rockstar' as masculine-coded."""
        text = "We need a rockstar developer."
        result = detector.detect(text)
        assert len(result.flags) == 1
        flag = result.flags[0]
        assert flag.bias_type == BiasType.GENDER
        assert flag.phrase.lower() == "rockstar"
        assert flag.severity in [BiasSeverity.MEDIUM, BiasSeverity.HIGH]
        assert flag.suggestion is not None

    def test_detects_ninja(self, detector: GenderBiasDetector) -> None:
        """Test detection of 'ninja' as masculine-coded."""
        text = "Looking for a coding ninja."
        result = detector.detect(text)
        assert len(result.flags) == 1
        assert result.flags[0].phrase.lower() == "ninja"

    def test_detects_guru(self, detector: GenderBiasDetector) -> None:
        """Test detection of 'guru' as masculine-coded."""
        text = "We need a marketing guru to drive growth."
        result = detector.detect(text)
        assert len(result.flags) == 1
        assert result.flags[0].phrase.lower() == "guru"

    def test_detects_dominant(self, detector: GenderBiasDetector) -> None:
        """Test detection of 'dominant' as masculine-coded."""
        text = "The ideal candidate has a dominant personality."
        result = detector.detect(text)
        assert len(result.flags) == 1
        assert result.flags[0].phrase.lower() == "dominant"

    def test_detects_aggressive(self, detector: GenderBiasDetector) -> None:
        """Test detection of 'aggressive' as masculine-coded."""
        text = "We need aggressive sales targets to be met."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_multiple_biased_terms(self, detector: GenderBiasDetector) -> None:
        """Test detection of multiple masculine-coded terms."""
        text = "We need a rockstar ninja developer who is competitive and dominant."
        result = detector.detect(text)
        assert len(result.flags) >= 3

    def test_detects_gendered_pronouns(self, detector: GenderBiasDetector) -> None:
        """Test detection of gendered pronouns in job requirements."""
        text = "The candidate must demonstrate that he can lead a team."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        # Should suggest they/them or neutral alternative

    def test_detects_gendered_titles(self, detector: GenderBiasDetector) -> None:
        """Test detection of gendered job titles."""
        text = "We are hiring a salesman for our retail division."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        flag = result.flags[0]
        assert "salesman" in flag.phrase.lower()
        assert flag.suggestion is not None

    def test_detects_chairman(self, detector: GenderBiasDetector) -> None:
        """Test detection of 'chairman' as gendered title."""
        text = "Report directly to the chairman of the board."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_position_tracking(self, detector: GenderBiasDetector) -> None:
        """Test that position tracking is accurate."""
        text = "We need a rockstar."
        result = detector.detect(text)
        assert len(result.flags) == 1
        flag = result.flags[0]
        start, end = flag.position
        assert text[start:end].lower() == "rockstar"

    def test_case_insensitive_detection(self, detector: GenderBiasDetector) -> None:
        """Test detection works regardless of case."""
        text = "Looking for a ROCKSTAR developer."
        result = detector.detect(text)
        assert len(result.flags) == 1

    def test_provides_explanations(self, detector: GenderBiasDetector) -> None:
        """Test that flags include explanations."""
        text = "Need a rockstar coder."
        result = detector.detect(text)
        assert len(result.flags) == 1
        assert len(result.flags[0].explanation) > 0

    def test_provides_suggestions(self, detector: GenderBiasDetector) -> None:
        """Test that flags include suggestions when available."""
        text = "We need a salesman."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        flag = result.flags[0]
        assert flag.suggestion is not None
        assert "salesperson" in flag.suggestion.lower() or "sales" in flag.suggestion.lower()

    def test_empty_text(self, detector: GenderBiasDetector) -> None:
        """Test handling of empty text."""
        result = detector.detect("")
        assert len(result.flags) == 0

    def test_whitespace_only_text(self, detector: GenderBiasDetector) -> None:
        """Test handling of whitespace-only text."""
        result = detector.detect("   \n\t  ")
        assert len(result.flags) == 0

    def test_result_has_correct_detector_type(self, detector: GenderBiasDetector) -> None:
        """Test DetectorResult has correct detector_type."""
        result = detector.detect("Some text here.")
        assert result.detector_type == "gender"
