"""Unit tests for BiasAnalyzer orchestrator.

TDD Red Phase: These tests define the expected behavior of BiasAnalyzer.
"""

import hashlib
from datetime import datetime
from unittest.mock import Mock

import pytest

from src.core.models import (
    AnalysisResult,
    BiasFlag,
    BiasSeverity,
    BiasType,
    DetectorResult,
)


class TestBiasAnalyzerInit:
    """Tests for BiasAnalyzer initialization."""

    def test_analyzer_accepts_list_of_detectors(self) -> None:
        """Analyzer should accept a list of detectors."""
        from src.core.analyzer import BiasAnalyzer

        mock_detector = Mock()
        mock_detector.detector_type = "test"

        analyzer = BiasAnalyzer(detectors=[mock_detector])

        assert len(analyzer.detectors) == 1

    def test_analyzer_with_no_detectors_raises_error(self) -> None:
        """Analyzer should raise ValueError if no detectors provided."""
        from src.core.analyzer import BiasAnalyzer

        with pytest.raises(ValueError, match="At least one detector"):
            BiasAnalyzer(detectors=[])

    def test_analyzer_with_empty_list_raises_error(self) -> None:
        """Analyzer should raise ValueError for empty detector list."""
        from src.core.analyzer import BiasAnalyzer

        with pytest.raises(ValueError):
            BiasAnalyzer(detectors=[])


class TestBiasAnalyzerAnalyze:
    """Tests for BiasAnalyzer.analyze() method."""

    def test_analyze_returns_analysis_result(self) -> None:
        """analyze() should return an AnalysisResult object."""
        from src.core.analyzer import BiasAnalyzer

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=[], confidence=1.0
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze("Test job description")

        assert isinstance(result, AnalysisResult)

    def test_analyze_calls_all_detectors(self) -> None:
        """analyze() should call detect() on all registered detectors."""
        from src.core.analyzer import BiasAnalyzer

        mock_detector1 = Mock()
        mock_detector1.detector_type = "gender"
        mock_detector1.detect.return_value = DetectorResult(
            detector_type="gender", flags=[], confidence=1.0
        )

        mock_detector2 = Mock()
        mock_detector2.detector_type = "age"
        mock_detector2.detect.return_value = DetectorResult(
            detector_type="age", flags=[], confidence=1.0
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector1, mock_detector2])
        analyzer.analyze("Test text")

        mock_detector1.detect.assert_called_once_with("Test text")
        mock_detector2.detect.assert_called_once_with("Test text")

    def test_analyze_aggregates_detector_results(self) -> None:
        """analyze() should include all detector results in response."""
        from src.core.analyzer import BiasAnalyzer

        flag1 = BiasFlag(
            bias_type=BiasType.GENDER,
            severity=BiasSeverity.HIGH,
            phrase="rockstar",
            position=(0, 8),
            explanation="Masculine-coded",
        )

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=[flag1], confidence=0.9
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze("rockstar developer")

        assert len(result.detector_results) == 1
        assert result.detector_results[0].detector_type == "gender"
        assert len(result.detector_results[0].flags) == 1


class TestBiasAnalyzerScoring:
    """Tests for BiasAnalyzer score calculation."""

    def test_perfect_score_with_no_flags(self) -> None:
        """Should return score 100 when no bias detected."""
        from src.core.analyzer import BiasAnalyzer

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=[], confidence=1.0
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze("Inclusive job description")

        assert result.overall_score == 100

    def test_score_deduction_for_high_severity(self) -> None:
        """Should deduct 15 points for HIGH severity flag."""
        from src.core.analyzer import BiasAnalyzer

        flag = BiasFlag(
            bias_type=BiasType.GENDER,
            severity=BiasSeverity.HIGH,
            phrase="rockstar",
            position=(0, 8),
            explanation="Masculine-coded",
        )

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=[flag], confidence=1.0
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze("Looking for a rockstar")

        assert result.overall_score == 85  # 100 - 15

    def test_score_deduction_multiple_flags(self) -> None:
        """Should accumulate deductions from multiple flags."""
        from src.core.analyzer import BiasAnalyzer

        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.HIGH,
                phrase="rockstar",
                position=(0, 8),
                explanation="Test",
            ),
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.MEDIUM,
                phrase="aggressive",
                position=(10, 20),
                explanation="Test",
            ),
        ]

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=flags, confidence=1.0
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze("rockstar aggressive")

        assert result.overall_score == 77  # 100 - 15 - 8

    def test_score_minimum_is_zero(self) -> None:
        """Score should not go below 0."""
        from src.core.analyzer import BiasAnalyzer

        # 10 HIGH severity flags = 150 point deduction
        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.HIGH,
                phrase=f"term{i}",
                position=(i * 10, i * 10 + 5),
                explanation="Test",
            )
            for i in range(10)
        ]

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=flags, confidence=1.0
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze("Very biased text")

        assert result.overall_score == 0


class TestBiasAnalyzerSummary:
    """Tests for BiasAnalyzer summary generation."""

    def test_summary_for_perfect_score(self) -> None:
        """Should generate positive summary for score 100."""
        from src.core.analyzer import BiasAnalyzer

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=[], confidence=1.0
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze("Inclusive text")

        assert "excellent" in result.summary.lower() or "no bias" in result.summary.lower()

    def test_summary_mentions_bias_count(self) -> None:
        """Summary should mention number of issues found."""
        from src.core.analyzer import BiasAnalyzer

        flags = [
            BiasFlag(
                bias_type=BiasType.GENDER,
                severity=BiasSeverity.MEDIUM,
                phrase="test",
                position=(0, 4),
                explanation="Test",
            )
        ]

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=flags, confidence=1.0
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze("test")

        assert "1" in result.summary or "one" in result.summary.lower()


class TestBiasAnalyzerMetadata:
    """Tests for AnalysisResult metadata."""

    def test_result_contains_text_hash(self) -> None:
        """Result should contain SHA256 hash of input text."""
        from src.core.analyzer import BiasAnalyzer

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=[], confidence=1.0
        )

        text = "Test text for hashing"
        expected_hash = hashlib.sha256(text.encode()).hexdigest()

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze(text)

        assert result.text_hash == expected_hash

    def test_result_contains_timestamp(self) -> None:
        """Result should contain ISO format timestamp."""
        from src.core.analyzer import BiasAnalyzer

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=[], confidence=1.0
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze("Test")

        # Verify it's a valid ISO timestamp
        datetime.fromisoformat(result.timestamp)


class TestBiasAnalyzerEdgeCases:
    """Edge case tests for BiasAnalyzer."""

    def test_analyze_empty_string(self) -> None:
        """Should handle empty string input."""
        from src.core.analyzer import BiasAnalyzer

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=[], confidence=1.0
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze("")

        assert result.overall_score == 100
        assert isinstance(result, AnalysisResult)

    def test_analyze_whitespace_only(self) -> None:
        """Should handle whitespace-only input."""
        from src.core.analyzer import BiasAnalyzer

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=[], confidence=1.0
        )

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze("   \n\t  ")

        assert isinstance(result, AnalysisResult)

    def test_analyze_very_long_text(self) -> None:
        """Should handle very long text input."""
        from src.core.analyzer import BiasAnalyzer

        mock_detector = Mock()
        mock_detector.detector_type = "gender"
        mock_detector.detect.return_value = DetectorResult(
            detector_type="gender", flags=[], confidence=1.0
        )

        long_text = "word " * 10000  # 50,000 characters

        analyzer = BiasAnalyzer(detectors=[mock_detector])
        result = analyzer.analyze(long_text)

        assert isinstance(result, AnalysisResult)
