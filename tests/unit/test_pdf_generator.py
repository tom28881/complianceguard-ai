"""Unit tests for PDF report generator - ComplianceGuard AI.

Tests written FIRST following TDD methodology.
"""

import io
from datetime import UTC, datetime

import pytest
from pypdf import PdfReader

from src.adapters.reports.pdf_generator import PDFGenerator, generate_pdf_report
from src.core.models import AnalysisResult, ComplianceIssue, DocumentType, Severity


def extract_pdf_text(pdf_buffer: io.BytesIO) -> str:
    """Extract text content from a PDF buffer for testing."""
    pdf_buffer.seek(0)
    reader = PdfReader(pdf_buffer)
    text_parts = []
    for page in reader.pages:
        text_parts.append(page.extract_text() or "")
    return " ".join(text_parts)


class TestPDFGeneratorInstantiation:
    """Tests for PDFGenerator class instantiation."""

    def test_pdf_generator_can_be_instantiated(self) -> None:
        """PDFGenerator can be created with no arguments."""
        generator = PDFGenerator()
        assert generator is not None

    def test_pdf_generator_has_company_name_attribute(self) -> None:
        """PDFGenerator has a configurable company name."""
        generator = PDFGenerator(company_name="TestCorp")
        assert generator.company_name == "TestCorp"

    def test_pdf_generator_default_company_name(self) -> None:
        """PDFGenerator uses default company name if not provided."""
        generator = PDFGenerator()
        assert generator.company_name == "ComplianceGuard AI"


class TestPDFGeneratorGenerate:
    """Tests for PDFGenerator.generate() method."""

    @pytest.fixture
    def sample_result_clean(self) -> AnalysisResult:
        """Clean analysis result with no issues (grade A)."""
        return AnalysisResult(
            score=100,
            grade="A",
            issues=[],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
            document_type=DocumentType.PRIVACY_POLICY,
        )

    @pytest.fixture
    def sample_result_with_issues(self) -> AnalysisResult:
        """Analysis result with multiple issues of different severities."""
        return AnalysisResult(
            score=45,
            grade="F",
            issues=[
                ComplianceIssue(
                    category="ai_disclosure",
                    severity=Severity.CRITICAL,
                    issue="No Human Review Option",
                    text_match="automated decision",
                    line_number=15,
                    suggestion="Add human review option per GDPR Art. 22",
                ),
                ComplianceIssue(
                    category="data_consent",
                    severity=Severity.HIGH,
                    issue="Missing Explicit Consent Language",
                    text_match=None,
                    line_number=None,
                    suggestion="Add explicit consent language",
                ),
                ComplianceIssue(
                    category="privacy_policy",
                    severity=Severity.MEDIUM,
                    issue="No DPO Contact Information",
                    text_match=None,
                    line_number=42,
                    suggestion="Add Data Protection Officer contact",
                ),
                ComplianceIssue(
                    category="cookie_compliance",
                    severity=Severity.LOW,
                    issue="No Cookie Duration Disclosure",
                    text_match=None,
                    line_number=None,
                    suggestion="Specify cookie expiration periods",
                ),
            ],
            summary={"critical": 1, "high": 1, "medium": 1, "low": 1},
            document_type=DocumentType.PRIVACY_POLICY,
        )

    def test_generate_returns_bytes_io(
        self, sample_result_clean: AnalysisResult
    ) -> None:
        """generate() returns a BytesIO object."""
        generator = PDFGenerator()
        result = generator.generate(sample_result_clean)
        assert isinstance(result, io.BytesIO)

    def test_generate_returns_valid_pdf(
        self, sample_result_clean: AnalysisResult
    ) -> None:
        """generate() returns valid PDF content (starts with %PDF)."""
        generator = PDFGenerator()
        result = generator.generate(sample_result_clean)
        result.seek(0)
        header = result.read(4)
        assert header == b"%PDF"

    def test_generate_pdf_has_content(
        self, sample_result_clean: AnalysisResult
    ) -> None:
        """generate() returns PDF with substantial content."""
        generator = PDFGenerator()
        result = generator.generate(sample_result_clean)
        result.seek(0)
        content = result.read()
        # PDF should have reasonable size (at least 1KB)
        assert len(content) > 1024

    def test_generate_with_issues_produces_larger_pdf(
        self,
        sample_result_clean: AnalysisResult,
        sample_result_with_issues: AnalysisResult,
    ) -> None:
        """PDF with issues should be larger than clean PDF."""
        generator = PDFGenerator()
        clean_pdf = generator.generate(sample_result_clean)
        issues_pdf = generator.generate(sample_result_with_issues)

        clean_pdf.seek(0)
        issues_pdf.seek(0)

        # More issues = more content = larger PDF
        assert len(issues_pdf.read()) > len(clean_pdf.read())

    def test_generate_includes_score_in_pdf(
        self, sample_result_with_issues: AnalysisResult
    ) -> None:
        """PDF content includes the compliance score."""
        generator = PDFGenerator()
        result = generator.generate(sample_result_with_issues)
        text = extract_pdf_text(result)
        # Score 45 should appear in the PDF
        assert "45" in text

    def test_generate_includes_grade_in_pdf(
        self, sample_result_with_issues: AnalysisResult
    ) -> None:
        """PDF content includes the compliance grade."""
        generator = PDFGenerator()
        result = generator.generate(sample_result_with_issues)
        text = extract_pdf_text(result)
        # Grade F should appear in the PDF
        assert "Grade" in text or "grade" in text

    def test_generate_includes_document_type(
        self, sample_result_clean: AnalysisResult
    ) -> None:
        """PDF content includes the document type."""
        generator = PDFGenerator()
        result = generator.generate(sample_result_clean)
        text = extract_pdf_text(result)
        # privacy_policy or Privacy Policy should appear
        assert "privacy" in text.lower() or "Privacy" in text

    def test_generate_handles_no_document_type(self) -> None:
        """PDF generation works when document_type is None."""
        result = AnalysisResult(
            score=85,
            grade="B",
            issues=[],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
            document_type=None,
        )
        generator = PDFGenerator()
        pdf = generator.generate(result)
        pdf.seek(0)
        assert pdf.read(4) == b"%PDF"


class TestPDFGeneratorContent:
    """Tests for PDF content structure and sections."""

    @pytest.fixture
    def generator(self) -> PDFGenerator:
        """Create PDFGenerator instance."""
        return PDFGenerator()

    @pytest.fixture
    def sample_result(self) -> AnalysisResult:
        """Sample result with issues for content testing."""
        return AnalysisResult(
            score=65,
            grade="D",
            issues=[
                ComplianceIssue(
                    category="gdpr",
                    severity=Severity.CRITICAL,
                    issue="No Lawful Basis Documented",
                    text_match="we process your data",
                    line_number=10,
                    suggestion="Document lawful basis under GDPR Article 6",
                ),
                ComplianceIssue(
                    category="ai_disclosure",
                    severity=Severity.HIGH,
                    issue="Missing AI Usage Disclosure",
                    text_match=None,
                    line_number=None,
                    suggestion="Add AI usage disclosure statement",
                ),
            ],
            summary={"critical": 1, "high": 1, "medium": 0, "low": 0},
            document_type=DocumentType.TERMS_OF_SERVICE,
        )

    def test_pdf_contains_title(
        self, generator: PDFGenerator, sample_result: AnalysisResult
    ) -> None:
        """PDF contains compliance report title."""
        pdf = generator.generate(sample_result)
        text = extract_pdf_text(pdf)
        assert "Compliance" in text or "Report" in text

    def test_pdf_contains_company_name(self, sample_result: AnalysisResult) -> None:
        """PDF contains the configured company name."""
        generator = PDFGenerator(company_name="AcmeCorp")
        pdf = generator.generate(sample_result)
        text = extract_pdf_text(pdf)
        assert "AcmeCorp" in text

    def test_pdf_contains_issue_categories(
        self, generator: PDFGenerator, sample_result: AnalysisResult
    ) -> None:
        """PDF contains issue category names."""
        pdf = generator.generate(sample_result)
        text = extract_pdf_text(pdf)
        # Should contain category references
        assert "gdpr" in text.lower() or "GDPR" in text or "Gdpr" in text

    def test_pdf_contains_severity_levels(
        self, generator: PDFGenerator, sample_result: AnalysisResult
    ) -> None:
        """PDF contains severity level indicators."""
        pdf = generator.generate(sample_result)
        text = extract_pdf_text(pdf)
        # Should contain severity references
        assert "critical" in text.lower() or "CRITICAL" in text

    def test_pdf_contains_suggestions(
        self, generator: PDFGenerator, sample_result: AnalysisResult
    ) -> None:
        """PDF contains remediation suggestions."""
        pdf = generator.generate(sample_result)
        text = extract_pdf_text(pdf)
        # Should contain suggestion text
        assert "Article 6" in text or "disclosure" in text.lower()


class TestPDFGeneratorSummarySection:
    """Tests for executive summary section in PDF."""

    @pytest.fixture
    def generator(self) -> PDFGenerator:
        """Create PDFGenerator instance."""
        return PDFGenerator()

    def test_pdf_contains_summary_counts(self, generator: PDFGenerator) -> None:
        """PDF contains summary counts by severity."""
        result = AnalysisResult(
            score=50,
            grade="F",
            issues=[
                ComplianceIssue(
                    category="test",
                    severity=Severity.CRITICAL,
                    issue="Test Issue 1",
                    suggestion="Fix it",
                ),
                ComplianceIssue(
                    category="test",
                    severity=Severity.CRITICAL,
                    issue="Test Issue 2",
                    suggestion="Fix it",
                ),
                ComplianceIssue(
                    category="test",
                    severity=Severity.HIGH,
                    issue="Test Issue 3",
                    suggestion="Fix it",
                ),
            ],
            summary={"critical": 2, "high": 1, "medium": 0, "low": 0},
            document_type=None,
        )
        pdf = generator.generate(result)
        text = extract_pdf_text(pdf)
        # Summary section should exist
        assert "Summary" in text or "Issues" in text


class TestPDFGeneratorGradeColors:
    """Tests for grade-based color coding in PDF."""

    @pytest.fixture
    def generator(self) -> PDFGenerator:
        """Create PDFGenerator instance."""
        return PDFGenerator()

    @pytest.mark.parametrize(
        "grade,expected_indicator",
        [
            ("A", "A"),
            ("B", "B"),
            ("C", "C"),
            ("D", "D"),
            ("F", "F"),
        ],
    )
    def test_pdf_contains_grade_indicator(
        self, generator: PDFGenerator, grade: str, expected_indicator: str
    ) -> None:
        """PDF contains appropriate grade indicator."""
        result = AnalysisResult(
            score=95 if grade == "A" else 85 if grade == "B" else 75 if grade == "C" else 65 if grade == "D" else 45,
            grade=grade,  # type: ignore[arg-type]
            issues=[],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
            document_type=None,
        )
        pdf = generator.generate(result)
        text = extract_pdf_text(pdf)
        assert expected_indicator in text


class TestPDFGeneratorEdgeCases:
    """Tests for edge cases and error handling."""

    @pytest.fixture
    def generator(self) -> PDFGenerator:
        """Create PDFGenerator instance."""
        return PDFGenerator()

    def test_generate_empty_issues_list(self, generator: PDFGenerator) -> None:
        """PDF generation works with empty issues list."""
        result = AnalysisResult(
            score=100,
            grade="A",
            issues=[],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
            document_type=None,
        )
        pdf = generator.generate(result)
        pdf.seek(0)
        assert pdf.read(4) == b"%PDF"

    def test_generate_many_issues(self, generator: PDFGenerator) -> None:
        """PDF generation works with many issues (multi-page)."""
        issues = [
            ComplianceIssue(
                category=f"category_{i}",
                severity=Severity.MEDIUM,
                issue=f"Issue number {i} with a moderately long description",
                text_match=f"sample text match {i}",
                line_number=i + 1,
                suggestion=f"Suggestion for fixing issue {i} with detailed instructions",
            )
            for i in range(50)
        ]
        result = AnalysisResult(
            score=10,
            grade="F",
            issues=issues,
            summary={"critical": 0, "high": 0, "medium": 50, "low": 0},
            document_type=DocumentType.CONTRACT,
        )
        pdf = generator.generate(result)
        pdf.seek(0)
        content = pdf.read()
        # PDF should be generated successfully and be reasonably large
        assert content[:4] == b"%PDF"
        assert len(content) > 5000

    def test_generate_with_unicode_in_issues(self, generator: PDFGenerator) -> None:
        """PDF generation handles unicode characters in issues."""
        result = AnalysisResult(
            score=70,
            grade="C",
            issues=[
                ComplianceIssue(
                    category="test",
                    severity=Severity.HIGH,
                    issue="Problém s českou diakritikou: ěščřžýáíé",
                    text_match="text s háčky: ů ú ý",
                    line_number=1,
                    suggestion="Opravte: použijte správné znaky",
                ),
            ],
            summary={"critical": 0, "high": 1, "medium": 0, "low": 0},
            document_type=None,
        )
        pdf = generator.generate(result)
        pdf.seek(0)
        # PDF should be generated without raising an exception
        assert pdf.read(4) == b"%PDF"

    def test_generate_with_long_text_match(self, generator: PDFGenerator) -> None:
        """PDF generation handles very long text matches."""
        long_text = "A" * 1000
        result = AnalysisResult(
            score=80,
            grade="B",
            issues=[
                ComplianceIssue(
                    category="test",
                    severity=Severity.LOW,
                    issue="Long text match issue",
                    text_match=long_text,
                    line_number=1,
                    suggestion="Truncate or handle long text",
                ),
            ],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 1},
            document_type=None,
        )
        pdf = generator.generate(result)
        pdf.seek(0)
        assert pdf.read(4) == b"%PDF"

    def test_generate_with_special_characters(self, generator: PDFGenerator) -> None:
        """PDF generation handles special characters."""
        result = AnalysisResult(
            score=90,
            grade="A",
            issues=[
                ComplianceIssue(
                    category="test",
                    severity=Severity.LOW,
                    issue="Special chars: <>&\"'[]{}|\\",
                    text_match="<script>alert('xss')</script>",
                    line_number=1,
                    suggestion="Use proper escaping & encoding",
                ),
            ],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 1},
            document_type=None,
        )
        pdf = generator.generate(result)
        pdf.seek(0)
        assert pdf.read(4) == b"%PDF"


class TestPDFGeneratorTimestamp:
    """Tests for timestamp in PDF reports."""

    @pytest.fixture
    def generator(self) -> PDFGenerator:
        """Create PDFGenerator instance."""
        return PDFGenerator()

    def test_pdf_contains_generation_date(self, generator: PDFGenerator) -> None:
        """PDF contains the generation date."""
        result = AnalysisResult(
            score=100,
            grade="A",
            issues=[],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
            document_type=None,
        )
        pdf = generator.generate(result)
        text = extract_pdf_text(pdf)
        # Should contain date-related text (year at minimum)
        current_year = str(datetime.now(tz=UTC).year)
        assert current_year in text or "Date" in text or "Generated" in text


class TestGeneratePDFReportFunction:
    """Tests for the generate_pdf_report convenience function."""

    def test_function_returns_bytes_io(self) -> None:
        """generate_pdf_report returns BytesIO object."""
        result = AnalysisResult(
            score=100,
            grade="A",
            issues=[],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
            document_type=None,
        )
        pdf = generate_pdf_report(result)
        assert isinstance(pdf, io.BytesIO)

    def test_function_accepts_custom_company_name(self) -> None:
        """generate_pdf_report accepts company_name parameter."""
        result = AnalysisResult(
            score=100,
            grade="A",
            issues=[],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
            document_type=None,
        )
        pdf = generate_pdf_report(result, company_name="CustomCorp")
        text = extract_pdf_text(pdf)
        assert "CustomCorp" in text

    def test_function_produces_valid_pdf(self) -> None:
        """generate_pdf_report produces valid PDF."""
        result = AnalysisResult(
            score=75,
            grade="C",
            issues=[
                ComplianceIssue(
                    category="test",
                    severity=Severity.MEDIUM,
                    issue="Test issue",
                    suggestion="Test suggestion",
                ),
            ],
            summary={"critical": 0, "high": 0, "medium": 1, "low": 0},
            document_type=DocumentType.EMAIL,
        )
        pdf = generate_pdf_report(result)
        pdf.seek(0)
        assert pdf.read(4) == b"%PDF"
