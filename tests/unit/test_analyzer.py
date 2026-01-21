"""Unit tests for ComplianceAnalyzer - TDD RED phase.

Tests written BEFORE implementation according to ARCHITECTURE.md section 3.1.
"""

from collections.abc import Sequence
from typing import cast

from src.core.models import (
    AnalysisResult,
    ComplianceIssue,
    DocumentType,
    Severity,
)
from src.core.protocols import ComplianceDetector

# ============================================================================
# Test Fixtures: Mock Detectors for testing
# ============================================================================


class MockEmptyDetector:
    """Mock detector that returns no issues."""

    def __init__(self, category_name: str = "mock_empty") -> None:
        self._category = category_name

    @property
    def category(self) -> str:
        return self._category

    def detect(self, text: str) -> list[ComplianceIssue]:
        return []


class MockSingleIssueDetector:
    """Mock detector that always returns one issue."""

    def __init__(
        self,
        category_name: str = "mock_single",
        severity: Severity = Severity.HIGH,
    ) -> None:
        self._category = category_name
        self._severity = severity

    @property
    def category(self) -> str:
        return self._category

    def detect(self, text: str) -> list[ComplianceIssue]:
        return [
            ComplianceIssue(
                category=self._category,
                severity=self._severity,
                issue=f"Mock issue from {self._category}",
                text_match="mock text",
                line_number=1,
                suggestion="Fix this mock issue",
            )
        ]


class MockMultiIssueDetector:
    """Mock detector that returns multiple issues."""

    def __init__(self, category_name: str = "mock_multi") -> None:
        self._category = category_name

    @property
    def category(self) -> str:
        return self._category

    def detect(self, text: str) -> list[ComplianceIssue]:
        return [
            ComplianceIssue(
                category=self._category,
                severity=Severity.CRITICAL,
                issue="Critical mock issue",
                suggestion="Fix critical",
            ),
            ComplianceIssue(
                category=self._category,
                severity=Severity.HIGH,
                issue="High mock issue",
                suggestion="Fix high",
            ),
            ComplianceIssue(
                category=self._category,
                severity=Severity.MEDIUM,
                issue="Medium mock issue",
                suggestion="Fix medium",
            ),
        ]


class MockTextSensitiveDetector:
    """Mock detector that returns issues based on text content."""

    def __init__(self, category_name: str = "mock_sensitive") -> None:
        self._category = category_name

    @property
    def category(self) -> str:
        return self._category

    def detect(self, text: str) -> list[ComplianceIssue]:
        issues: list[ComplianceIssue] = []
        if "problem" in text.lower():
            issues.append(
                ComplianceIssue(
                    category=self._category,
                    severity=Severity.HIGH,
                    issue="Problem found in text",
                    text_match="problem",
                    suggestion="Remove the problem",
                )
            )
        return issues


# ============================================================================
# Tests: ComplianceAnalyzer Creation
# ============================================================================


class TestComplianceAnalyzerCreation:
    """Test ComplianceAnalyzer instantiation."""

    def test_create_analyzer_with_no_detectors(self) -> None:
        """Analyzer can be created with no detectors."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[])
        assert analyzer is not None

    def test_create_analyzer_with_single_detector(self) -> None:
        """Analyzer can be created with one detector."""
        from src.core.analyzer import ComplianceAnalyzer

        detector = MockEmptyDetector()
        analyzer = ComplianceAnalyzer(detectors=[detector])
        assert analyzer is not None

    def test_create_analyzer_with_multiple_detectors(self) -> None:
        """Analyzer can be created with multiple detectors."""
        from src.core.analyzer import ComplianceAnalyzer

        detectors: Sequence[ComplianceDetector] = cast(
            Sequence[ComplianceDetector],
            [
                MockEmptyDetector("detector1"),
                MockEmptyDetector("detector2"),
                MockSingleIssueDetector("detector3"),
            ],
        )
        analyzer = ComplianceAnalyzer(detectors=detectors)
        assert analyzer is not None

    def test_analyzer_stores_detectors(self) -> None:
        """Analyzer stores provided detectors."""
        from src.core.analyzer import ComplianceAnalyzer

        detectors: Sequence[ComplianceDetector] = cast(
            Sequence[ComplianceDetector],
            [MockEmptyDetector(), MockSingleIssueDetector()],
        )
        analyzer = ComplianceAnalyzer(detectors=detectors)
        assert len(analyzer.detectors) == 2


# ============================================================================
# Tests: analyze() Method - Basic Behavior
# ============================================================================


class TestAnalyzeMethodBasic:
    """Test basic behavior of ComplianceAnalyzer.analyze()."""

    def test_analyze_returns_analysis_result(self) -> None:
        """analyze() returns an AnalysisResult."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[])
        result = analyzer.analyze("Some text to analyze")

        assert isinstance(result, AnalysisResult)

    def test_analyze_with_no_detectors_returns_perfect_score(self) -> None:
        """With no detectors, analysis returns score 100."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[])
        result = analyzer.analyze("Any text")

        assert result.score == 100
        assert result.grade == "A"
        assert result.issues == []

    def test_analyze_with_empty_text(self) -> None:
        """analyze() handles empty text."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[MockEmptyDetector()])
        result = analyzer.analyze("")

        assert isinstance(result, AnalysisResult)
        assert result.score == 100

    def test_analyze_with_whitespace_only_text(self) -> None:
        """analyze() handles whitespace-only text."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[MockEmptyDetector()])
        result = analyzer.analyze("   \n\t  ")

        assert isinstance(result, AnalysisResult)


# ============================================================================
# Tests: analyze() - Detector Integration
# ============================================================================


class TestAnalyzeDetectorIntegration:
    """Test ComplianceAnalyzer integration with detectors."""

    def test_analyze_calls_all_detectors(self) -> None:
        """analyze() calls detect() on all registered detectors."""
        from src.core.analyzer import ComplianceAnalyzer

        # Each detector returns 1 issue
        detectors = [
            MockSingleIssueDetector("detector1"),
            MockSingleIssueDetector("detector2"),
            MockSingleIssueDetector("detector3"),
        ]
        analyzer = ComplianceAnalyzer(detectors=detectors)
        result = analyzer.analyze("Test text")

        # Should have 3 issues (1 from each detector)
        assert len(result.issues) == 3

    def test_analyze_aggregates_issues_from_all_detectors(self) -> None:
        """analyze() collects issues from all detectors."""
        from src.core.analyzer import ComplianceAnalyzer

        detectors: Sequence[ComplianceDetector] = cast(
            Sequence[ComplianceDetector],
            [
                MockMultiIssueDetector("cat1"),  # 3 issues
                MockSingleIssueDetector("cat2"),  # 1 issue
            ],
        )
        analyzer = ComplianceAnalyzer(detectors=detectors)
        result = analyzer.analyze("Test")

        assert len(result.issues) == 4

    def test_analyze_preserves_issue_categories(self) -> None:
        """analyze() preserves issue categories from detectors."""
        from src.core.analyzer import ComplianceAnalyzer

        detectors = [
            MockSingleIssueDetector("ai_disclosure"),
            MockSingleIssueDetector("gdpr"),
        ]
        analyzer = ComplianceAnalyzer(detectors=detectors)
        result = analyzer.analyze("Test")

        categories = {issue.category for issue in result.issues}
        assert "ai_disclosure" in categories
        assert "gdpr" in categories

    def test_analyze_passes_text_to_detectors(self) -> None:
        """analyze() passes the text to detector.detect()."""
        from src.core.analyzer import ComplianceAnalyzer

        # This detector finds issues only if "problem" is in text
        detector = MockTextSensitiveDetector()
        analyzer = ComplianceAnalyzer(detectors=[detector])

        result_no_issue = analyzer.analyze("Normal text here")
        assert len(result_no_issue.issues) == 0

        result_with_issue = analyzer.analyze("This has a problem")
        assert len(result_with_issue.issues) == 1


# ============================================================================
# Tests: analyze() - Scoring Integration
# ============================================================================


class TestAnalyzeScoringIntegration:
    """Test ComplianceAnalyzer scoring behavior."""

    def test_analyze_calculates_score_based_on_issues(self) -> None:
        """analyze() score reflects severity of issues."""
        from src.core.analyzer import ComplianceAnalyzer

        # HIGH severity = 15 point deduction
        detector = MockSingleIssueDetector(severity=Severity.HIGH)
        analyzer = ComplianceAnalyzer(detectors=[detector])
        result = analyzer.analyze("Test")

        assert result.score == 85  # 100 - 15

    def test_analyze_calculates_grade(self) -> None:
        """analyze() calculates grade based on score."""
        from src.core.analyzer import ComplianceAnalyzer

        # CRITICAL = 25 points
        detector = MockSingleIssueDetector(severity=Severity.CRITICAL)
        analyzer = ComplianceAnalyzer(detectors=[detector])
        result = analyzer.analyze("Test")

        assert result.score == 75  # 100 - 25
        assert result.grade == "C"

    def test_analyze_respects_category_cap(self) -> None:
        """analyze() respects MAX_CATEGORY_DEDUCTION per category."""
        from src.core.analyzer import ComplianceAnalyzer

        # MockMultiIssueDetector returns critical(25) + high(15) + medium(8) = 48
        # But category cap is 30, so only 30 deducted
        detector = MockMultiIssueDetector("single_category")
        analyzer = ComplianceAnalyzer(detectors=[detector])
        result = analyzer.analyze("Test")

        # 100 - 30 (capped) = 70
        assert result.score == 70

    def test_analyze_multiple_categories_deduct_independently(self) -> None:
        """Each category can deduct up to MAX_CATEGORY_DEDUCTION."""
        from src.core.analyzer import ComplianceAnalyzer

        # Two detectors in different categories, each with CRITICAL issue (25 pts)
        detectors = [
            MockSingleIssueDetector("category1", Severity.CRITICAL),
            MockSingleIssueDetector("category2", Severity.CRITICAL),
        ]
        analyzer = ComplianceAnalyzer(detectors=detectors)
        result = analyzer.analyze("Test")

        # 100 - 25 - 25 = 50
        assert result.score == 50
        assert result.grade == "F"


# ============================================================================
# Tests: analyze() - Summary Generation
# ============================================================================


class TestAnalyzeSummary:
    """Test ComplianceAnalyzer summary generation."""

    def test_analyze_generates_summary(self) -> None:
        """analyze() generates summary with severity counts."""
        from src.core.analyzer import ComplianceAnalyzer

        detector = MockMultiIssueDetector()  # critical, high, medium
        analyzer = ComplianceAnalyzer(detectors=[detector])
        result = analyzer.analyze("Test")

        assert "critical" in result.summary
        assert "high" in result.summary
        assert "medium" in result.summary
        assert "low" in result.summary

    def test_analyze_summary_counts_correct(self) -> None:
        """Summary counts match actual issue severities."""
        from src.core.analyzer import ComplianceAnalyzer

        detector = MockMultiIssueDetector()  # 1 critical, 1 high, 1 medium
        analyzer = ComplianceAnalyzer(detectors=[detector])
        result = analyzer.analyze("Test")

        assert result.summary["critical"] == 1
        assert result.summary["high"] == 1
        assert result.summary["medium"] == 1
        assert result.summary["low"] == 0

    def test_analyze_empty_summary_when_no_issues(self) -> None:
        """Summary has zero counts when no issues detected."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[MockEmptyDetector()])
        result = analyzer.analyze("Test")

        assert result.summary["critical"] == 0
        assert result.summary["high"] == 0
        assert result.summary["medium"] == 0
        assert result.summary["low"] == 0


# ============================================================================
# Tests: analyze() - Document Type
# ============================================================================


class TestAnalyzeDocumentType:
    """Test ComplianceAnalyzer document type handling."""

    def test_analyze_accepts_document_type(self) -> None:
        """analyze() accepts optional document_type parameter."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[])
        result = analyzer.analyze("Test", document_type=DocumentType.PRIVACY_POLICY)

        assert result.document_type == DocumentType.PRIVACY_POLICY

    def test_analyze_document_type_default_none(self) -> None:
        """analyze() document_type defaults to None."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[])
        result = analyzer.analyze("Test")

        assert result.document_type is None

    def test_analyze_all_document_types(self) -> None:
        """analyze() works with all DocumentType values."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[])

        for doc_type in DocumentType:
            result = analyzer.analyze("Test", document_type=doc_type)
            assert result.document_type == doc_type


# ============================================================================
# Tests: Default Detectors Factory
# ============================================================================


class TestDefaultDetectorsFactory:
    """Test factory function for creating analyzer with default detectors."""

    def test_create_default_analyzer(self) -> None:
        """create_default_analyzer() returns analyzer with all 5 detectors."""
        from src.core.analyzer import create_default_analyzer

        analyzer = create_default_analyzer()

        # Should have 5 detectors (ai_disclosure, data_consent, privacy_policy,
        # cookie_compliance, gdpr)
        assert len(analyzer.detectors) == 5

    def test_default_analyzer_has_all_categories(self) -> None:
        """Default analyzer has all expected detector categories."""
        from src.core.analyzer import create_default_analyzer

        analyzer = create_default_analyzer()
        categories = {d.category for d in analyzer.detectors}

        assert "ai_disclosure" in categories
        assert "data_consent" in categories
        assert "privacy_policy" in categories
        assert "cookie_compliance" in categories
        assert "gdpr" in categories

    def test_default_analyzer_detectors_implement_protocol(self) -> None:
        """Default analyzer detectors implement ComplianceDetector protocol."""
        from src.core.analyzer import create_default_analyzer

        analyzer = create_default_analyzer()

        for detector in analyzer.detectors:
            assert isinstance(detector, ComplianceDetector)


# ============================================================================
# Tests: Integration with Real Detectors
# ============================================================================


class TestRealDetectorIntegration:
    """Integration tests with actual detector implementations."""

    def test_analyze_with_ai_disclosure_detector(self) -> None:
        """ComplianceAnalyzer works with AIDisclosureDetector."""
        from src.core.analyzer import ComplianceAnalyzer
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        detector = AIDisclosureDetector()
        analyzer = ComplianceAnalyzer(detectors=[detector])

        # Text with AI context keywords that triggers absence detection
        # Context: "automated decision" is present, but "human review" is missing
        text = "Our service uses automated decision making to process your data."
        result = analyzer.analyze(text)

        assert isinstance(result, AnalysisResult)
        # Should detect missing human review option (ai_002) because
        # context pattern "automated decision" is present but required
        # phrase "human review" is missing
        assert len(result.issues) > 0

    def test_analyze_with_all_default_detectors(self) -> None:
        """ComplianceAnalyzer works with all default detectors."""
        from src.core.analyzer import create_default_analyzer

        analyzer = create_default_analyzer()

        # Text with multiple compliance issues
        text = """
        Privacy Policy

        We collect your data and use AI to make decisions about you.
        By using our site, cookies are automatically set.
        We may share your information with third parties.
        """

        result = analyzer.analyze(text, document_type=DocumentType.PRIVACY_POLICY)

        assert isinstance(result, AnalysisResult)
        assert result.score >= 0
        assert result.score <= 100
        assert result.grade in ["A", "B", "C", "D", "F"]

    def test_compliant_document_gets_high_score(self) -> None:
        """A compliant document should get a high score."""
        from src.core.analyzer import create_default_analyzer

        analyzer = create_default_analyzer()

        # Well-written privacy policy with proper disclosures
        # Must include all required phrases to avoid absence detection
        text = """
        Privacy Policy

        Data Controller: ComplianceGuard Ltd, 123 Privacy Street

        1. Data Collection
        We collect personal data with your explicit consent for the following purposes:
        - To provide our services
        - To improve user experience

        2. Legal Basis
        We process your data based on legitimate interest and your consent.
        We document our lawful basis for all processing activities.

        3. AI Usage Disclosure
        This service uses artificial intelligence to analyze documents.
        You may request human review of any automated decision.
        Our AI systems do not make fully automated decisions without human oversight.
        The automated system considers factors such as document type, keywords,
        and pattern matching to make decisions about compliance scoring.

        4. Data Processing Agreement
        All third-party processors have signed data processing agreements.
        We maintain records of processing activities (ROPA).

        5. Your Rights
        You have the right to access, rectify, erase, and port your data.
        You can withdraw consent at any time.
        Contact our DPO at dpo@example.com.
        File complaints with your supervisory authority.

        6. Data Retention
        We retain data for 2 years after account closure.

        7. Third Party Disclosure
        We share data with payment processors under strict agreements.
        We use third-party cookies from: Google Analytics (analytics).

        8. International Transfers
        Data may be transferred to US servers with Standard Contractual Clauses.

        9. Cookie Policy
        We use cookies only with your prior consent.
        You can accept or reject cookies.
        You can change cookie preferences at any time.
        Session cookies expire after 30 minutes.
        We use third-party analytics cookies from Google Analytics.
        These providers may collect data as described in their privacy policies.

        10. Data Subject Access Request (DSAR)
        Submit requests to privacy@example.com.
        We respond within 30 days.

        11. Data Protection Impact Assessment
        We conduct DPIAs for high-risk processing.

        12. Breach Notification
        We will notify you of data breaches within 72 hours.

        13. Sub-processors
        List of sub-processors available upon request.
        """

        result = analyzer.analyze(text, document_type=DocumentType.PRIVACY_POLICY)

        # A compliant document should score well (C or better given our strict rules)
        # Note: Our detectors are strict, so even well-written policies may have minor issues
        assert result.score >= 70, f"Expected score >= 70, got {result.score}"
        assert result.grade in ["A", "B", "C"]


# ============================================================================
# Tests: Edge Cases
# ============================================================================


class TestEdgeCases:
    """Test edge cases for ComplianceAnalyzer."""

    def test_analyze_very_long_text(self) -> None:
        """analyze() handles very long text."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[MockEmptyDetector()])
        long_text = "word " * 100000  # ~500KB of text
        result = analyzer.analyze(long_text)

        assert isinstance(result, AnalysisResult)

    def test_analyze_unicode_text(self) -> None:
        """analyze() handles unicode text."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[MockEmptyDetector()])
        unicode_text = "Données personnelles \u00e9 \u4e2d\u6587 \u0420\u0443\u0441\u0441\u043a\u0438\u0439 \ud83d\udcdd"
        result = analyzer.analyze(unicode_text)

        assert isinstance(result, AnalysisResult)

    def test_analyze_text_with_special_characters(self) -> None:
        """analyze() handles text with special characters."""
        from src.core.analyzer import ComplianceAnalyzer

        analyzer = ComplianceAnalyzer(detectors=[MockEmptyDetector()])
        special_text = "Test <script>alert('xss')</script> & \"quotes\" 'apostrophe'"
        result = analyzer.analyze(special_text)

        assert isinstance(result, AnalysisResult)

    def test_analyzer_is_reusable(self) -> None:
        """Same analyzer instance can be used multiple times."""
        from src.core.analyzer import ComplianceAnalyzer

        detector = MockTextSensitiveDetector()
        analyzer = ComplianceAnalyzer(detectors=[detector])

        result1 = analyzer.analyze("Normal text")
        result2 = analyzer.analyze("Text with problem")
        result3 = analyzer.analyze("Another normal text")

        assert len(result1.issues) == 0
        assert len(result2.issues) == 1
        assert len(result3.issues) == 0
