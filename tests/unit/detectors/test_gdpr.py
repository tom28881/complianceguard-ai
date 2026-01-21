"""
Tests for GDPRComplianceDetector.

TDD RED Phase - Tests written BEFORE implementation.
Covers GDPR general compliance requirements (Articles 5, 6, 12, 28, 30, 33, 35).
"""

from src.core.detectors.gdpr import GDPRComplianceDetector
from src.core.models import Severity


class TestGDPRComplianceDetectorBasics:
    """Basic functionality tests."""

    def test_detector_has_correct_category(self) -> None:
        """Detector category should be 'gdpr'."""
        detector = GDPRComplianceDetector()
        assert detector.category == "gdpr"

    def test_detector_implements_protocol(self) -> None:
        """Detector should implement ComplianceDetector protocol."""
        from src.core.protocols import ComplianceDetector

        detector = GDPRComplianceDetector()
        assert isinstance(detector, ComplianceDetector)

    def test_compliant_document_returns_no_issues(self) -> None:
        """A fully compliant GDPR document should return no issues."""
        detector = GDPRComplianceDetector()
        compliant_text = """
        Data Protection Policy

        1. Lawful Basis for Processing
        We process personal data on the following lawful bases under Article 6 GDPR:
        - Consent: Where you have given explicit consent
        - Contract: Where processing is necessary for a contract
        - Legitimate Interest: For business purposes with documented assessment

        2. Data Processing Agreements
        All our data processors have signed Data Processing Agreements (DPAs).
        Sub-processors are notified and approved in writing.
        We maintain a list of all sub-processors.

        3. Records of Processing Activities
        We maintain Records of Processing Activities (ROPA) as required by Article 30.
        Our data inventory documents all processing purposes, categories, and retention.

        4. Data Minimization
        We collect only data that is necessary for the specified purpose.
        Data is limited to what is adequate and relevant.

        5. Data Subject Rights
        You can submit a Data Subject Access Request (DSAR).
        We respond to all requests within 30 days.
        You have the right to access, rectify, erase, and port your data.

        6. Data Protection Impact Assessment
        We conduct Data Protection Impact Assessments (DPIAs) for high-risk processing.
        All new projects involving personal data undergo risk assessment.

        7. Data Breach Notification
        We will notify the supervisory authority within 72 hours of a breach.
        Affected individuals will be informed without undue delay.

        8. Sub-processor Management
        All sub-processors are contractually bound to GDPR requirements.
        We maintain an up-to-date list of sub-processors.
        """
        issues = detector.detect(compliant_text)
        assert len(issues) == 0


class TestGDPR001NoLawfulBasisDocumented:
    """Tests for gdpr_001: No Lawful Basis Documented (Article 6)."""

    def test_detects_missing_lawful_basis(self) -> None:
        """Should detect when lawful basis for processing is not documented."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We collect and process your personal data.
        Your information helps us improve our services.
        """
        issues = detector.detect(text)
        lawful_issues = [i for i in issues if i.issue == "No Lawful Basis Documented"]
        assert len(lawful_issues) == 1
        assert lawful_issues[0].severity == Severity.CRITICAL
        assert lawful_issues[0].category == "gdpr"

    def test_no_issue_when_lawful_basis_mentioned(self) -> None:
        """Should not flag when lawful basis is documented."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We process personal data on the lawful basis of consent under Article 6 GDPR.
        """
        issues = detector.detect(text)
        lawful_issues = [i for i in issues if i.issue == "No Lawful Basis Documented"]
        assert len(lawful_issues) == 0

    def test_accepts_various_lawful_basis_phrases(self) -> None:
        """Should accept various ways of expressing lawful basis."""
        detector = GDPRComplianceDetector()
        phrases = [
            "lawful basis for processing",
            "legal basis under GDPR",
            "processing is based on consent",
            "legitimate interest assessment",
            "contract necessity",
            "Article 6 GDPR",
            "legal ground for processing",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            lawful_issues = [i for i in issues if i.issue == "No Lawful Basis Documented"]
            assert len(lawful_issues) == 0, f"Should accept: {phrase}"


class TestGDPR002NoDataProcessingAgreement:
    """Tests for gdpr_002: No Data Processing Agreement (Article 28)."""

    def test_detects_missing_dpa(self) -> None:
        """Should detect when DPA is not mentioned with vendors."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We use third-party services like Google Analytics and AWS.
        Our vendors help us process customer data.
        """
        issues = detector.detect(text)
        dpa_issues = [i for i in issues if i.issue == "No Data Processing Agreement"]
        assert len(dpa_issues) == 1
        assert dpa_issues[0].severity == Severity.HIGH

    def test_no_issue_when_dpa_mentioned(self) -> None:
        """Should not flag when DPA is mentioned."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We use third-party services. All vendors have signed Data Processing Agreements.
        """
        issues = detector.detect(text)
        dpa_issues = [i for i in issues if i.issue == "No Data Processing Agreement"]
        assert len(dpa_issues) == 0

    def test_accepts_various_dpa_phrases(self) -> None:
        """Should accept various ways of expressing DPA."""
        detector = GDPRComplianceDetector()
        phrases = [
            "data processing agreement",
            "DPA in place",
            "processor agreement signed",
            "Article 28 compliant contract",
            "data processor contract",
            "processing agreement with vendors",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            dpa_issues = [i for i in issues if i.issue == "No Data Processing Agreement"]
            assert len(dpa_issues) == 0, f"Should accept: {phrase}"


class TestGDPR003NoRecordsOfProcessingActivities:
    """Tests for gdpr_003: No Records of Processing Activities (Article 30)."""

    def test_detects_missing_ropa(self) -> None:
        """Should detect when ROPA is not mentioned."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We process personal data for various purposes.
        Data is collected from multiple sources.
        """
        issues = detector.detect(text)
        ropa_issues = [i for i in issues if i.issue == "No Records of Processing Activities"]
        assert len(ropa_issues) == 1
        assert ropa_issues[0].severity == Severity.HIGH

    def test_no_issue_when_ropa_mentioned(self) -> None:
        """Should not flag when ROPA is documented."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We maintain Records of Processing Activities as required by Article 30.
        """
        issues = detector.detect(text)
        ropa_issues = [i for i in issues if i.issue == "No Records of Processing Activities"]
        assert len(ropa_issues) == 0

    def test_accepts_various_ropa_phrases(self) -> None:
        """Should accept various ways of expressing ROPA."""
        detector = GDPRComplianceDetector()
        phrases = [
            "records of processing activities",
            "ROPA maintained",
            "Article 30 records",
            "data inventory",
            "processing register",
            "register of processing operations",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            ropa_issues = [i for i in issues if i.issue == "No Records of Processing Activities"]
            assert len(ropa_issues) == 0, f"Should accept: {phrase}"


class TestGDPR004DataMinimizationViolation:
    """Tests for gdpr_004: Data Minimization Violation (Article 5(1)(c)) - presence rule."""

    def test_detects_excessive_data_collection(self) -> None:
        """Should detect language suggesting excessive data collection."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We collect all user data for future use.
        All information you provide will be stored indefinitely.
        """
        issues = detector.detect(text)
        minimization_issues = [i for i in issues if i.issue == "Data Minimization Violation"]
        assert len(minimization_issues) >= 1
        assert minimization_issues[0].severity == Severity.HIGH

    def test_detects_unlimited_purposes(self) -> None:
        """Should detect vague or unlimited processing purposes."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        Data may be used for any purpose we deem necessary.
        """
        issues = detector.detect(text)
        minimization_issues = [i for i in issues if i.issue == "Data Minimization Violation"]
        assert len(minimization_issues) >= 1

    def test_no_issue_for_limited_collection(self) -> None:
        """Should not flag when data minimization is practiced."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We collect only the data necessary for the specified purpose.
        Data is limited to what is adequate and relevant.
        """
        issues = detector.detect(text)
        minimization_issues = [i for i in issues if i.issue == "Data Minimization Violation"]
        assert len(minimization_issues) == 0

    def test_detects_various_excessive_phrases(self) -> None:
        """Should detect various excessive data collection phrases."""
        detector = GDPRComplianceDetector()
        problematic_phrases = [
            "collect all user data",
            "as much information as possible",
            "any purpose we see fit",
            "unlimited data retention",
            "store everything indefinitely",
        ]
        for phrase in problematic_phrases:
            issues = detector.detect(phrase)
            minimization_issues = [i for i in issues if i.issue == "Data Minimization Violation"]
            assert len(minimization_issues) >= 1, f"Should flag: {phrase}"


class TestGDPR005NoDSARProcess:
    """Tests for gdpr_005: No DSAR Process (Articles 12, 15-22)."""

    def test_detects_missing_dsar_process(self) -> None:
        """Should detect when DSAR process is not explained."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We collect and process your personal data.
        Contact us for any questions.
        """
        issues = detector.detect(text)
        dsar_issues = [i for i in issues if i.issue == "No DSAR Process"]
        assert len(dsar_issues) == 1
        assert dsar_issues[0].severity == Severity.CRITICAL

    def test_no_issue_when_dsar_explained(self) -> None:
        """Should not flag when DSAR process is explained."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        You can submit a Data Subject Access Request (DSAR).
        We respond to all requests within 30 days.
        """
        issues = detector.detect(text)
        dsar_issues = [i for i in issues if i.issue == "No DSAR Process"]
        assert len(dsar_issues) == 0

    def test_accepts_various_dsar_phrases(self) -> None:
        """Should accept various ways of explaining DSAR."""
        detector = GDPRComplianceDetector()
        phrases = [
            "data subject access request",
            "DSAR submission",
            "request access to your data",
            "exercise your rights",
            "right to access your information",
            "respond within 30 days",
            "one month response time",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            dsar_issues = [i for i in issues if i.issue == "No DSAR Process"]
            assert len(dsar_issues) == 0, f"Should accept: {phrase}"


class TestGDPR006NoDPIAProcess:
    """Tests for gdpr_006: No DPIA Process (Article 35)."""

    def test_detects_missing_dpia_for_high_risk(self) -> None:
        """Should detect when DPIA is not mentioned for high-risk processing."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We use automated profiling to make decisions about users.
        Large scale processing of sensitive data is performed.
        """
        issues = detector.detect(text)
        dpia_issues = [i for i in issues if i.issue == "No DPIA Process"]
        assert len(dpia_issues) == 1
        assert dpia_issues[0].severity == Severity.HIGH

    def test_no_issue_when_dpia_mentioned(self) -> None:
        """Should not flag when DPIA is documented."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We use automated profiling. A Data Protection Impact Assessment has been conducted.
        """
        issues = detector.detect(text)
        dpia_issues = [i for i in issues if i.issue == "No DPIA Process"]
        assert len(dpia_issues) == 0

    def test_accepts_various_dpia_phrases(self) -> None:
        """Should accept various ways of expressing DPIA."""
        detector = GDPRComplianceDetector()
        phrases = [
            "data protection impact assessment",
            "DPIA conducted",
            "impact assessment completed",
            "Article 35 assessment",
            "privacy impact assessment",
            "risk assessment performed",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            dpia_issues = [i for i in issues if i.issue == "No DPIA Process"]
            assert len(dpia_issues) == 0, f"Should accept: {phrase}"


class TestGDPR007NoBreachNotificationProcess:
    """Tests for gdpr_007: No Breach Notification Process (Articles 33/34)."""

    def test_detects_missing_breach_notification(self) -> None:
        """Should detect when breach notification process is not documented."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We take data security seriously.
        Your data is protected with encryption.
        """
        issues = detector.detect(text)
        breach_issues = [i for i in issues if i.issue == "No Breach Notification Process"]
        assert len(breach_issues) == 1
        assert breach_issues[0].severity == Severity.HIGH

    def test_no_issue_when_breach_notification_explained(self) -> None:
        """Should not flag when breach notification is explained."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        In case of a data breach, we will notify the supervisory authority within 72 hours.
        Affected individuals will be informed without undue delay.
        """
        issues = detector.detect(text)
        breach_issues = [i for i in issues if i.issue == "No Breach Notification Process"]
        assert len(breach_issues) == 0

    def test_accepts_various_breach_notification_phrases(self) -> None:
        """Should accept various ways of explaining breach notification."""
        detector = GDPRComplianceDetector()
        phrases = [
            "notify within 72 hours",
            "data breach notification",
            "inform supervisory authority",
            "report security incidents",
            "breach response procedure",
            "incident notification process",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            breach_issues = [i for i in issues if i.issue == "No Breach Notification Process"]
            assert len(breach_issues) == 0, f"Should accept: {phrase}"


class TestGDPR008NoSubProcessorManagement:
    """Tests for gdpr_008: No Sub-processor Management (Article 28)."""

    def test_detects_missing_subprocessor_info(self) -> None:
        """Should detect when sub-processor management is not documented."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We share data with various service providers.
        Third parties help us deliver our services.
        """
        issues = detector.detect(text)
        subprocessor_issues = [i for i in issues if i.issue == "No Sub-processor Management"]
        assert len(subprocessor_issues) == 1
        assert subprocessor_issues[0].severity == Severity.MEDIUM

    def test_no_issue_when_subprocessor_management_explained(self) -> None:
        """Should not flag when sub-processor management is documented."""
        detector = GDPRComplianceDetector()
        text = """
        Privacy Policy

        We share data with various service providers.
        All sub-processors are listed and contractually bound to GDPR requirements.
        """
        issues = detector.detect(text)
        subprocessor_issues = [i for i in issues if i.issue == "No Sub-processor Management"]
        assert len(subprocessor_issues) == 0

    def test_accepts_various_subprocessor_phrases(self) -> None:
        """Should accept various ways of explaining sub-processor management."""
        detector = GDPRComplianceDetector()
        phrases = [
            "sub-processor list",
            "list of sub-processors",
            "subprocessor management",
            "third-party processors documented",
            "processor notification",
            "approved sub-processors",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            subprocessor_issues = [i for i in issues if i.issue == "No Sub-processor Management"]
            assert len(subprocessor_issues) == 0, f"Should accept: {phrase}"


class TestGDPRComplianceDetectorLineNumbers:
    """Tests for line number tracking in detected issues."""

    def test_returns_correct_line_number_for_presence(self) -> None:
        """Should return the correct line number for presence rule issues."""
        detector = GDPRComplianceDetector()
        text = """Line 1
Line 2
Line 3
We collect all user data indefinitely.
Line 5"""
        issues = detector.detect(text)
        minimization_issues = [i for i in issues if i.issue == "Data Minimization Violation"]
        assert len(minimization_issues) >= 1
        assert minimization_issues[0].line_number == 4


class TestGDPRComplianceDetectorMultipleIssues:
    """Tests for detecting multiple issues in a single document."""

    def test_detects_multiple_issues(self) -> None:
        """Should detect multiple compliance issues in one document."""
        detector = GDPRComplianceDetector()
        non_compliant_text = """
        Privacy Policy

        We process personal data for our business.
        """
        issues = detector.detect(non_compliant_text)
        # Should find multiple absence issues
        assert len(issues) >= 4  # At least 4 different issues expected

    def test_categorizes_issues_correctly(self) -> None:
        """All detected issues should have 'gdpr' category."""
        detector = GDPRComplianceDetector()
        text = "We process personal data."
        issues = detector.detect(text)
        for issue in issues:
            assert issue.category == "gdpr"
