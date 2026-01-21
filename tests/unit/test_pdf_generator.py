"""Unit tests for PDF report generator."""

import io

import pytest

from src.adapters.reports.pdf_generator import PDFReportGenerator
from src.core.models import (
    AnalysisResult,
    BiasFlag,
    BiasSeverity,
    BiasType,
    DetectorResult,
)


@pytest.fixture
def sample_analysis_result() -> AnalysisResult:
    """Create a sample analysis result for testing."""
    return AnalysisResult(
        text_hash="abc123def456",
        overall_score=72,
        detector_results=[
            DetectorResult(
                detector_type="gender",
                flags=[
                    BiasFlag(
                        bias_type=BiasType.GENDER,
                        severity=BiasSeverity.MEDIUM,
                        phrase="rockstar",
                        position=(25, 33),
                        explanation="Masculine-coded term that may discourage female applicants",
                        suggestion="skilled developer",
                    ),
                    BiasFlag(
                        bias_type=BiasType.GENDER,
                        severity=BiasSeverity.LOW,
                        phrase="ninja",
                        position=(50, 55),
                        explanation="Masculine-coded term",
                        suggestion="expert",
                    ),
                ],
                confidence=0.95,
            ),
            DetectorResult(
                detector_type="age",
                flags=[
                    BiasFlag(
                        bias_type=BiasType.AGE,
                        severity=BiasSeverity.HIGH,
                        phrase="digital native",
                        position=(100, 114),
                        explanation="Age-discriminatory term targeting younger applicants",
                        suggestion="tech-savvy",
                    ),
                ],
                confidence=0.90,
            ),
        ],
        summary="3 bias indicators detected",
        timestamp="2026-01-21T10:30:00Z",
    )


@pytest.fixture
def clean_analysis_result() -> AnalysisResult:
    """Create an analysis result with no bias detected."""
    return AnalysisResult(
        text_hash="clean123hash",
        overall_score=100,
        detector_results=[
            DetectorResult(detector_type="gender", flags=[], confidence=1.0),
            DetectorResult(detector_type="age", flags=[], confidence=1.0),
            DetectorResult(detector_type="ability", flags=[], confidence=1.0),
        ],
        summary="No bias indicators detected",
        timestamp="2026-01-21T11:00:00Z",
    )


@pytest.fixture
def pdf_generator() -> PDFReportGenerator:
    """Create a PDF generator instance."""
    return PDFReportGenerator()


class TestPDFReportGenerator:
    """Tests for PDFReportGenerator class."""

    def test_generator_has_generate_method(
        self, pdf_generator: PDFReportGenerator
    ) -> None:
        """Generator should have a generate method."""
        assert hasattr(pdf_generator, "generate")
        assert callable(pdf_generator.generate)

    def test_generate_returns_bytes(
        self,
        pdf_generator: PDFReportGenerator,
        sample_analysis_result: AnalysisResult,
    ) -> None:
        """Generate should return PDF as bytes."""
        result = pdf_generator.generate(sample_analysis_result)
        assert isinstance(result, bytes)

    def test_generate_returns_valid_pdf(
        self,
        pdf_generator: PDFReportGenerator,
        sample_analysis_result: AnalysisResult,
    ) -> None:
        """Generated PDF should start with PDF magic bytes."""
        result = pdf_generator.generate(sample_analysis_result)
        # PDF files start with %PDF-
        assert result.startswith(b"%PDF-")

    def test_generate_pdf_is_not_empty(
        self,
        pdf_generator: PDFReportGenerator,
        sample_analysis_result: AnalysisResult,
    ) -> None:
        """Generated PDF should have substantial content."""
        result = pdf_generator.generate(sample_analysis_result)
        # A proper PDF with content should be at least 1KB
        assert len(result) > 1000

    def test_generate_with_no_bias(
        self,
        pdf_generator: PDFReportGenerator,
        clean_analysis_result: AnalysisResult,
    ) -> None:
        """Generator should handle analysis with no bias flags."""
        result = pdf_generator.generate(clean_analysis_result)
        assert isinstance(result, bytes)
        assert result.startswith(b"%PDF-")

    def test_generate_to_buffer(
        self,
        pdf_generator: PDFReportGenerator,
        sample_analysis_result: AnalysisResult,
    ) -> None:
        """Generator should support writing to a buffer."""
        buffer = io.BytesIO()
        pdf_generator.generate_to_buffer(sample_analysis_result, buffer)
        buffer.seek(0)
        content = buffer.read()
        assert content.startswith(b"%PDF-")

    def test_pdf_has_substantial_size_with_content(
        self,
        pdf_generator: PDFReportGenerator,
        sample_analysis_result: AnalysisResult,
    ) -> None:
        """PDF with bias flags should be larger than minimal PDF."""
        result = pdf_generator.generate(sample_analysis_result)
        # A PDF with tables and content should be several KB
        assert len(result) > 2000

    def test_pdf_generator_processes_all_flags(
        self,
        pdf_generator: PDFReportGenerator,
        sample_analysis_result: AnalysisResult,
    ) -> None:
        """Generator should process all bias flags from result."""
        # Verify the generator collects flags correctly
        all_flags = pdf_generator._collect_all_flags(sample_analysis_result)
        assert len(all_flags) == 3  # 2 gender + 1 age flags
        # Verify sorting by severity (HIGH first)
        assert all_flags[0].severity == BiasSeverity.HIGH
        assert all_flags[0].phrase == "digital native"

    def test_pdf_different_for_different_inputs(
        self,
        pdf_generator: PDFReportGenerator,
        sample_analysis_result: AnalysisResult,
        clean_analysis_result: AnalysisResult,
    ) -> None:
        """Different analysis results should produce different PDFs."""
        result1 = pdf_generator.generate(sample_analysis_result)
        result2 = pdf_generator.generate(clean_analysis_result)
        assert result1 != result2

    def test_generator_accepts_custom_title(self) -> None:
        """Generator should accept custom report title."""
        generator = PDFReportGenerator(title="Custom Report Title")
        assert generator.title == "Custom Report Title"

    def test_default_title(self, pdf_generator: PDFReportGenerator) -> None:
        """Generator should have a default title."""
        assert pdf_generator.title == "FairHire AI Bias Analysis Report"


class TestPDFReportGeneratorEdgeCases:
    """Edge case tests for PDFReportGenerator."""

    def test_empty_detector_results(self, pdf_generator: PDFReportGenerator) -> None:
        """Generator should handle empty detector results list."""
        result = AnalysisResult(
            text_hash="empty123",
            overall_score=100,
            detector_results=[],
            summary="No analysis performed",
            timestamp="2026-01-21T12:00:00Z",
        )
        pdf_bytes = pdf_generator.generate(result)
        assert pdf_bytes.startswith(b"%PDF-")

    def test_long_phrase_truncation(self, pdf_generator: PDFReportGenerator) -> None:
        """Generator should handle very long phrases."""
        long_phrase = "x" * 500
        result = AnalysisResult(
            text_hash="long123",
            overall_score=50,
            detector_results=[
                DetectorResult(
                    detector_type="gender",
                    flags=[
                        BiasFlag(
                            bias_type=BiasType.GENDER,
                            severity=BiasSeverity.LOW,
                            phrase=long_phrase,
                            position=(0, 500),
                            explanation="Test long phrase",
                            suggestion=None,
                        ),
                    ],
                    confidence=0.8,
                ),
            ],
            summary="1 bias indicator detected",
            timestamp="2026-01-21T12:00:00Z",
        )
        pdf_bytes = pdf_generator.generate(result)
        assert pdf_bytes.startswith(b"%PDF-")

    def test_special_characters_in_content(
        self, pdf_generator: PDFReportGenerator
    ) -> None:
        """Generator should handle special characters."""
        result = AnalysisResult(
            text_hash="special123",
            overall_score=80,
            detector_results=[
                DetectorResult(
                    detector_type="ability",
                    flags=[
                        BiasFlag(
                            bias_type=BiasType.ABILITY,
                            severity=BiasSeverity.MEDIUM,
                            phrase="<script>alert('xss')</script>",
                            position=(0, 30),
                            explanation="Test with special chars: <>&\"'",
                            suggestion="Use safe text",
                        ),
                    ],
                    confidence=0.85,
                ),
            ],
            summary="Contains special chars: <>&",
            timestamp="2026-01-21T12:00:00Z",
        )
        pdf_bytes = pdf_generator.generate(result)
        assert pdf_bytes.startswith(b"%PDF-")

    def test_unicode_characters(self, pdf_generator: PDFReportGenerator) -> None:
        """Generator should handle unicode characters."""
        result = AnalysisResult(
            text_hash="unicode123",
            overall_score=90,
            detector_results=[
                DetectorResult(
                    detector_type="gender",
                    flags=[
                        BiasFlag(
                            bias_type=BiasType.GENDER,
                            severity=BiasSeverity.LOW,
                            phrase="développeur",
                            position=(0, 11),
                            explanation="Test unicode: café, naïve, résumé",
                            suggestion="developer",
                        ),
                    ],
                    confidence=0.75,
                ),
            ],
            summary="Unicode test: 日本語, 中文, emoji 🎉",
            timestamp="2026-01-21T12:00:00Z",
        )
        pdf_bytes = pdf_generator.generate(result)
        assert pdf_bytes.startswith(b"%PDF-")


class TestPDFReportGeneratorSeverityColors:
    """Tests for severity color coding in PDF."""

    def test_severity_color_mapping_high(
        self, pdf_generator: PDFReportGenerator
    ) -> None:
        """High severity should map to red color."""
        color = pdf_generator.SEVERITY_COLORS[BiasSeverity.HIGH]
        # Red color should have high red component
        assert color.red > 0.7
        assert color.green < 0.5

    def test_severity_color_mapping_medium(
        self, pdf_generator: PDFReportGenerator
    ) -> None:
        """Medium severity should map to orange color."""
        color = pdf_generator.SEVERITY_COLORS[BiasSeverity.MEDIUM]
        # Orange has high red, medium green
        assert color.red > 0.7
        assert color.green > 0.3

    def test_severity_color_mapping_low(
        self, pdf_generator: PDFReportGenerator
    ) -> None:
        """Low severity should map to yellow color."""
        color = pdf_generator.SEVERITY_COLORS[BiasSeverity.LOW]
        # Yellow has high red and green
        assert color.red > 0.7
        assert color.green > 0.7

    def test_score_color_excellent(self, pdf_generator: PDFReportGenerator) -> None:
        """Excellent score (80+) should be green."""
        color = pdf_generator._get_score_color(85)
        assert color == pdf_generator.SCORE_COLORS["excellent"]

    def test_score_color_good(self, pdf_generator: PDFReportGenerator) -> None:
        """Good score (60-79) should be light green."""
        color = pdf_generator._get_score_color(70)
        assert color == pdf_generator.SCORE_COLORS["good"]

    def test_score_color_fair(self, pdf_generator: PDFReportGenerator) -> None:
        """Fair score (40-59) should be orange."""
        color = pdf_generator._get_score_color(50)
        assert color == pdf_generator.SCORE_COLORS["fair"]

    def test_score_color_poor(self, pdf_generator: PDFReportGenerator) -> None:
        """Poor score (0-39) should be red."""
        color = pdf_generator._get_score_color(25)
        assert color == pdf_generator.SCORE_COLORS["poor"]

    def test_score_color_coding_produces_different_pdfs(
        self, pdf_generator: PDFReportGenerator
    ) -> None:
        """Score color coding should produce different PDFs."""
        low_score_result = AnalysisResult(
            text_hash="low123",
            overall_score=25,
            detector_results=[],
            summary="Many issues",
            timestamp="2026-01-21T12:00:00Z",
        )
        high_score_result = AnalysisResult(
            text_hash="high123",
            overall_score=95,
            detector_results=[],
            summary="Few issues",
            timestamp="2026-01-21T12:00:00Z",
        )

        low_pdf = pdf_generator.generate(low_score_result)
        high_pdf = pdf_generator.generate(high_score_result)

        # Both should be valid PDFs
        assert low_pdf.startswith(b"%PDF-")
        assert high_pdf.startswith(b"%PDF-")
        # They should be different (different scores rendered)
        assert low_pdf != high_pdf
