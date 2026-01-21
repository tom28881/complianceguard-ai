"""Unit tests for domain models."""

import pytest
from pydantic import ValidationError

from src.core.models import (
    AnalysisResult,
    BiasFlag,
    BiasSeverity,
    BiasType,
    DetectorResult,
)


class TestBiasFlag:
    """Tests for BiasFlag model."""

    def test_create_valid_bias_flag(self) -> None:
        """Test creating a valid BiasFlag."""
        flag = BiasFlag(
            bias_type=BiasType.GENDER,
            severity=BiasSeverity.MEDIUM,
            phrase="rockstar",
            position=(25, 33),
            explanation="Masculine-coded term",
            suggestion="skilled developer",
        )
        assert flag.bias_type == BiasType.GENDER
        assert flag.severity == BiasSeverity.MEDIUM
        assert flag.phrase == "rockstar"
        assert flag.position == (25, 33)
        assert flag.suggestion == "skilled developer"

    def test_bias_flag_without_suggestion(self) -> None:
        """Test BiasFlag can have None suggestion."""
        flag = BiasFlag(
            bias_type=BiasType.AGE,
            severity=BiasSeverity.LOW,
            phrase="digital native",
            position=(0, 14),
            explanation="Age-biased term",
            suggestion=None,
        )
        assert flag.suggestion is None

    def test_bias_flag_serialization(self) -> None:
        """Test BiasFlag serializes to dict correctly."""
        flag = BiasFlag(
            bias_type=BiasType.ABILITY,
            severity=BiasSeverity.HIGH,
            phrase="crazy hours",
            position=(10, 21),
            explanation="Ableist language",
            suggestion="flexible hours",
        )
        data = flag.model_dump()
        assert data["bias_type"] == "ability"
        assert data["severity"] == "high"


class TestDetectorResult:
    """Tests for DetectorResult model."""

    def test_create_detector_result(self) -> None:
        """Test creating a valid DetectorResult."""
        result = DetectorResult(
            detector_type="gender",
            flags=[],
            confidence=0.95,
        )
        assert result.detector_type == "gender"
        assert result.flags == []
        assert result.confidence == 0.95

    def test_detector_result_with_flags(self) -> None:
        """Test DetectorResult with bias flags."""
        flag = BiasFlag(
            bias_type=BiasType.GENDER,
            severity=BiasSeverity.MEDIUM,
            phrase="ninja",
            position=(0, 5),
            explanation="Masculine-coded",
            suggestion="expert",
        )
        result = DetectorResult(
            detector_type="gender",
            flags=[flag],
            confidence=0.9,
        )
        assert len(result.flags) == 1
        assert result.flags[0].phrase == "ninja"

    def test_confidence_must_be_valid_range(self) -> None:
        """Test confidence must be between 0 and 1."""
        with pytest.raises(ValidationError):
            DetectorResult(
                detector_type="gender",
                flags=[],
                confidence=1.5,  # Invalid: > 1
            )

    def test_confidence_negative_invalid(self) -> None:
        """Test confidence cannot be negative."""
        with pytest.raises(ValidationError):
            DetectorResult(
                detector_type="gender",
                flags=[],
                confidence=-0.1,
            )


class TestAnalysisResult:
    """Tests for AnalysisResult model."""

    def test_create_analysis_result(self) -> None:
        """Test creating a valid AnalysisResult."""
        result = AnalysisResult(
            text_hash="abc123",
            overall_score=85,
            detector_results=[],
            summary="1 bias indicator detected",
            timestamp="2026-01-21T10:30:00Z",
        )
        assert result.overall_score == 85
        assert result.text_hash == "abc123"

    def test_score_must_be_0_to_100(self) -> None:
        """Test overall_score must be in valid range."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                text_hash="abc123",
                overall_score=150,  # Invalid: > 100
                detector_results=[],
                summary="Test",
                timestamp="2026-01-21T10:30:00Z",
            )

    def test_score_cannot_be_negative(self) -> None:
        """Test overall_score cannot be negative."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                text_hash="abc123",
                overall_score=-10,
                detector_results=[],
                summary="Test",
                timestamp="2026-01-21T10:30:00Z",
            )

    def test_perfect_score(self) -> None:
        """Test perfect score of 100 (no bias)."""
        result = AnalysisResult(
            text_hash="abc123",
            overall_score=100,
            detector_results=[],
            summary="No bias detected",
            timestamp="2026-01-21T10:30:00Z",
        )
        assert result.overall_score == 100


class TestBiasType:
    """Tests for BiasType enum."""

    def test_bias_types_exist(self) -> None:
        """Test all expected bias types exist."""
        assert BiasType.GENDER.value == "gender"
        assert BiasType.AGE.value == "age"
        assert BiasType.ABILITY.value == "ability"


class TestBiasSeverity:
    """Tests for BiasSeverity enum."""

    def test_severity_levels_exist(self) -> None:
        """Test all severity levels exist."""
        assert BiasSeverity.LOW.value == "low"
        assert BiasSeverity.MEDIUM.value == "medium"
        assert BiasSeverity.HIGH.value == "high"
