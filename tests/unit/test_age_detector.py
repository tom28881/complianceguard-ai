"""Unit tests for AgeBiasDetector."""

import pytest

from src.core.detectors.age import AgeBiasDetector
from src.core.models import BiasSeverity, BiasType


class TestAgeBiasDetector:
    """Tests for AgeBiasDetector."""

    @pytest.fixture
    def detector(self) -> AgeBiasDetector:
        """Create detector instance for testing."""
        return AgeBiasDetector()

    # === Basic Functionality Tests ===

    def test_detector_type(self, detector: AgeBiasDetector) -> None:
        """Test detector returns correct type identifier."""
        assert detector.detector_type == "age"

    def test_no_bias_in_neutral_text(self, detector: AgeBiasDetector) -> None:
        """Test no flags for neutral text."""
        text = "We are looking for a skilled software engineer with Python experience."
        result = detector.detect(text)
        assert len(result.flags) == 0
        assert result.confidence >= 0.8

    def test_result_has_correct_detector_type(self, detector: AgeBiasDetector) -> None:
        """Test DetectorResult has correct detector_type."""
        result = detector.detect("Some text here.")
        assert result.detector_type == "age"

    # === Youth-Coded Terms Detection ===

    def test_detects_digital_native(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'digital native' as age-biased."""
        text = "We need a digital native who understands social media."
        result = detector.detect(text)
        assert len(result.flags) == 1
        flag = result.flags[0]
        assert flag.bias_type == BiasType.AGE
        assert "digital native" in flag.phrase.lower()
        assert flag.severity == BiasSeverity.HIGH
        assert flag.suggestion is not None

    def test_detects_recent_graduate(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'recent graduate' as age-biased."""
        text = "Perfect for a recent graduate looking to start their career."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        flag = result.flags[0]
        assert "recent graduate" in flag.phrase.lower()
        assert flag.severity == BiasSeverity.HIGH

    def test_detects_young_and_energetic(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'young and energetic' as age-biased."""
        text = "Looking for young and energetic individuals to join our startup."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert any("young and energetic" in f.phrase.lower() for f in result.flags)

    def test_detects_young_team(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'young team' as age-biased."""
        text = "Join our young team of innovators."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert any("young team" in f.phrase.lower() for f in result.flags)

    def test_detects_fresh_perspective(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'fresh perspective' as age-coded."""
        text = "We need someone with a fresh perspective."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.MEDIUM

    def test_detects_startup_culture(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'start-up culture' as age-coded."""
        text = "Must thrive in a start-up culture environment."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_new_energy(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'new energy' as age-coded."""
        text = "Bring new energy to our marketing team."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    # === Experience Caps Detection ===

    def test_detects_experience_cap_no_more_than(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'no more than X years experience' pattern."""
        text = "Candidates should have no more than 5 years of experience."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        flag = result.flags[0]
        assert flag.severity == BiasSeverity.HIGH
        assert "cap" in flag.explanation.lower() or "maximum" in flag.explanation.lower()

    def test_detects_experience_cap_maximum(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'maximum of X years' pattern."""
        text = "Requirements: maximum of 7 years experience."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_experience_cap_up_to(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'up to X years' pattern."""
        text = "We require up to 10 years of industry experience."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_experience_range(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'X to Y years experience' range pattern."""
        text = "Must have 3 to 5 years experience in marketing."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.MEDIUM

    def test_detects_experience_range_with_dash(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'X-Y years experience' pattern."""
        text = "Requires 2-4 years experience."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_allows_minimum_experience(self, detector: AgeBiasDetector) -> None:
        """Test that minimum experience requirements are allowed."""
        text = "Requires at least 5 years of experience."
        result = detector.detect(text)
        # Should NOT flag minimum requirements
        assert len(result.flags) == 0

    def test_allows_plus_experience(self, detector: AgeBiasDetector) -> None:
        """Test that 'X+ years' format is allowed."""
        text = "Must have 5+ years of Python development experience."
        result = detector.detect(text)
        assert len(result.flags) == 0

    # === Age Proxy Terms Detection ===

    def test_detects_overqualified(self, detector: AgeBiasDetector) -> None:
        """Test detection of 'overqualified' as age proxy."""
        text = "We are not looking for overqualified candidates."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.HIGH

    # === Multiple Bias Detection ===

    def test_detects_multiple_age_biases(self, detector: AgeBiasDetector) -> None:
        """Test detection of multiple age-biased terms."""
        text = "Looking for a digital native with fresh perspective to join our young team."
        result = detector.detect(text)
        assert len(result.flags) >= 3

    # === Position and Metadata Tests ===

    def test_position_tracking(self, detector: AgeBiasDetector) -> None:
        """Test that position tracking is accurate."""
        text = "We need a digital native."
        result = detector.detect(text)
        assert len(result.flags) == 1
        flag = result.flags[0]
        start, end = flag.position
        assert text[start:end].lower() == "digital native"

    def test_case_insensitive_detection(self, detector: AgeBiasDetector) -> None:
        """Test detection works regardless of case."""
        text = "Looking for a DIGITAL NATIVE developer."
        result = detector.detect(text)
        assert len(result.flags) == 1

    def test_provides_explanations(self, detector: AgeBiasDetector) -> None:
        """Test that flags include explanations."""
        text = "Need a digital native coder."
        result = detector.detect(text)
        assert len(result.flags) == 1
        assert len(result.flags[0].explanation) > 0

    def test_provides_suggestions(self, detector: AgeBiasDetector) -> None:
        """Test that flags include suggestions when available."""
        text = "We need a digital native."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        flag = result.flags[0]
        assert flag.suggestion is not None

    # === Edge Cases ===

    def test_empty_text(self, detector: AgeBiasDetector) -> None:
        """Test handling of empty text."""
        result = detector.detect("")
        assert len(result.flags) == 0

    def test_whitespace_only_text(self, detector: AgeBiasDetector) -> None:
        """Test handling of whitespace-only text."""
        result = detector.detect("   \n\t  ")
        assert len(result.flags) == 0

    def test_confidence_for_long_text(self, detector: AgeBiasDetector) -> None:
        """Test confidence is higher for longer text."""
        short_text = "A job."
        long_text = "We are looking for a software engineer. " * 20
        short_result = detector.detect(short_text)
        long_result = detector.detect(long_text)
        assert long_result.confidence >= short_result.confidence
