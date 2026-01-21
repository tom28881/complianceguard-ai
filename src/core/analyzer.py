"""ComplianceAnalyzer orchestrator for ComplianceGuard AI.

Orchestrates all compliance detectors and aggregates results.
Based on ARCHITECTURE.md section 3.1 Data Flow.
"""

from collections.abc import Sequence

from src.core.detectors.ai_disclosure import AIDisclosureDetector
from src.core.detectors.cookie_compliance import CookieComplianceDetector
from src.core.detectors.data_consent import DataConsentDetector
from src.core.detectors.gdpr import GDPRComplianceDetector
from src.core.detectors.privacy_policy import PrivacyPolicyDetector
from src.core.models import AnalysisResult, ComplianceIssue, DocumentType
from src.core.protocols import ComplianceDetector
from src.core.scorer import ComplianceScorer


class ComplianceAnalyzer:
    """Orchestrates compliance detection pipeline.

    Coordinates multiple detectors to analyze text for compliance issues,
    aggregates results, and calculates overall compliance score.

    Attributes:
        detectors: Sequence of ComplianceDetector implementations to use.
    """

    def __init__(self, detectors: Sequence[ComplianceDetector]) -> None:
        """Initialize the ComplianceAnalyzer.

        Args:
            detectors: Sequence of detector instances implementing ComplianceDetector.
        """
        self._detectors = list(detectors)
        self._scorer = ComplianceScorer()

    @property
    def detectors(self) -> list[ComplianceDetector]:
        """Return list of registered detectors."""
        return self._detectors

    def analyze(
        self,
        text: str,
        document_type: DocumentType | None = None,
    ) -> AnalysisResult:
        """Analyze text for compliance issues.

        Runs all registered detectors against the text, aggregates issues,
        calculates score and grade, and returns complete analysis result.

        Args:
            text: Document text to analyze.
            document_type: Optional type of document being analyzed.

        Returns:
            AnalysisResult with score, grade, issues, and summary.
        """
        # Collect issues from all detectors
        all_issues: list[ComplianceIssue] = []
        for detector in self._detectors:
            issues = detector.detect(text)
            all_issues.extend(issues)

        # Calculate score and grade
        score = self._scorer.calculate(all_issues)
        grade = self._scorer.grade(score)

        # Generate summary
        summary = self._scorer.generate_summary(all_issues)

        return AnalysisResult(
            score=score,
            grade=grade,
            issues=all_issues,
            summary=summary,
            document_type=document_type,
        )


def create_default_analyzer() -> ComplianceAnalyzer:
    """Factory function to create analyzer with all default detectors.

    Creates a ComplianceAnalyzer pre-configured with all 5 compliance
    detectors: AI Disclosure, Data Consent, Privacy Policy,
    Cookie Compliance, and GDPR.

    Returns:
        ComplianceAnalyzer instance with all default detectors.
    """
    detectors: list[ComplianceDetector] = [
        AIDisclosureDetector(),
        DataConsentDetector(),
        PrivacyPolicyDetector(),
        CookieComplianceDetector(),
        GDPRComplianceDetector(),
    ]
    return ComplianceAnalyzer(detectors=detectors)
