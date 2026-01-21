"""
Tests for PrivacyPolicyDetector.

TDD RED Phase - Tests written BEFORE implementation.
Covers GDPR Articles 13 and 14 requirements for privacy policies.
"""

from src.core.detectors.privacy_policy import PrivacyPolicyDetector
from src.core.models import Severity


class TestPrivacyPolicyDetectorBasics:
    """Basic functionality tests."""

    def test_detector_has_correct_category(self) -> None:
        """Detector category should be 'privacy_policy'."""
        detector = PrivacyPolicyDetector()
        assert detector.category == "privacy_policy"

    def test_detector_implements_protocol(self) -> None:
        """Detector should implement ComplianceDetector protocol."""
        from src.core.protocols import ComplianceDetector

        detector = PrivacyPolicyDetector()
        assert isinstance(detector, ComplianceDetector)

    def test_compliant_policy_returns_no_issues(self) -> None:
        """A fully compliant privacy policy should return no issues."""
        detector = PrivacyPolicyDetector()
        compliant_text = """
        Privacy Policy

        1. Data Controller
        Company XYZ is the data controller. Our Data Protection Officer can be
        contacted at dpo@company.com.

        2. Data Retention
        We retain your personal data for 2 years after account closure.
        Data retention period: 24 months for transaction records.

        3. Third Party Sharing
        We share your data with the following third parties:
        - Payment processors
        - Analytics providers
        We disclose your information to service providers.

        4. International Transfers
        Your data may be transferred outside the EEA. We use Standard Contractual
        Clauses to ensure adequate protection for international data transfers.

        5. Your Rights
        You have the right to access your personal data.
        You have the right to rectification of inaccurate data.
        You have the right to erasure (right to be forgotten).
        You have the right to data portability.
        You may object to processing at any time.

        6. Supervisory Authority
        You have the right to lodge a complaint with a supervisory authority.
        Contact the Data Protection Authority in your country.

        7. Legal Basis
        We process your data based on:
        - Your consent (Art. 6(1)(a))
        - Contractual necessity (Art. 6(1)(b))
        - Legitimate interests (Art. 6(1)(f))
        """
        issues = detector.detect(compliant_text)
        assert len(issues) == 0


class TestPP001MissingDataRetentionPeriod:
    """Tests for pp_001: No Data Retention Period Specified."""

    def test_detects_missing_retention_period(self) -> None:
        """Should detect when no data retention period is mentioned."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        We collect your personal data for marketing purposes.
        We may share your data with partners.
        """
        issues = detector.detect(text)
        retention_issues = [i for i in issues if i.issue == "No Data Retention Period Specified"]
        assert len(retention_issues) == 1
        assert retention_issues[0].severity == Severity.HIGH
        assert retention_issues[0].category == "privacy_policy"

    def test_no_issue_when_retention_period_mentioned(self) -> None:
        """Should not flag when retention period is specified."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        Data Retention: We retain your data for 3 years.
        """
        issues = detector.detect(text)
        retention_issues = [i for i in issues if i.issue == "No Data Retention Period Specified"]
        assert len(retention_issues) == 0

    def test_accepts_various_retention_phrases(self) -> None:
        """Should accept various ways of expressing retention periods."""
        detector = PrivacyPolicyDetector()
        phrases = [
            "We store your data for 12 months",
            "retention period of 2 years",
            "data will be kept for 90 days",
            "we retain personal information for 6 months",
            "storage period: 1 year",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            retention_issues = [i for i in issues if i.issue == "No Data Retention Period Specified"]
            assert len(retention_issues) == 0, f"Should accept: {phrase}"


class TestPP002NoThirdPartyDisclosure:
    """Tests for pp_002: No Third Party Disclosure Information."""

    def test_detects_missing_third_party_info(self) -> None:
        """Should detect when third party sharing is not disclosed."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        We collect your email and name.
        Your data is stored securely.
        """
        issues = detector.detect(text)
        third_party_issues = [i for i in issues if i.issue == "No Third Party Disclosure Information"]
        assert len(third_party_issues) == 1
        assert third_party_issues[0].severity == Severity.HIGH

    def test_no_issue_when_third_parties_disclosed(self) -> None:
        """Should not flag when third party sharing is disclosed."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        We share your data with third parties including payment processors.
        """
        issues = detector.detect(text)
        third_party_issues = [i for i in issues if i.issue == "No Third Party Disclosure Information"]
        assert len(third_party_issues) == 0

    def test_accepts_various_third_party_phrases(self) -> None:
        """Should accept various ways of disclosing third party sharing."""
        detector = PrivacyPolicyDetector()
        phrases = [
            "We disclose your information to service providers",
            "third-party vendors may receive your data",
            "we share data with partners",
            "recipients of your personal data include",
            "data may be transferred to processors",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            third_party_issues = [i for i in issues if i.issue == "No Third Party Disclosure Information"]
            assert len(third_party_issues) == 0, f"Should accept: {phrase}"


class TestPP003NoInternationalTransferInfo:
    """Tests for pp_003: No International Transfer Information."""

    def test_detects_missing_international_transfer_info(self) -> None:
        """Should detect when international transfers are not disclosed."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        We process your data in our servers.
        Data is encrypted during transmission.
        """
        issues = detector.detect(text)
        transfer_issues = [i for i in issues if i.issue == "No International Transfer Information"]
        assert len(transfer_issues) == 1
        assert transfer_issues[0].severity == Severity.CRITICAL

    def test_no_issue_when_international_transfers_disclosed(self) -> None:
        """Should not flag when international transfers are disclosed."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        International Data Transfers: Your data may be transferred outside the EEA.
        We use Standard Contractual Clauses to ensure protection.
        """
        issues = detector.detect(text)
        transfer_issues = [i for i in issues if i.issue == "No International Transfer Information"]
        assert len(transfer_issues) == 0

    def test_accepts_various_transfer_phrases(self) -> None:
        """Should accept various ways of disclosing international transfers."""
        detector = PrivacyPolicyDetector()
        phrases = [
            "data may be transferred outside the European Economic Area",
            "cross-border data transfer to the United States",
            "we transfer data to countries outside the EU",
            "international data transfers are protected by",
            "data transferred to third countries",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            transfer_issues = [i for i in issues if i.issue == "No International Transfer Information"]
            assert len(transfer_issues) == 0, f"Should accept: {phrase}"


class TestPP004MissingDataSubjectRights:
    """Tests for pp_004: Missing Data Subject Rights Information."""

    def test_detects_missing_data_subject_rights(self) -> None:
        """Should detect when data subject rights are not mentioned."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        We collect and process your personal data.
        Contact us at privacy@company.com.
        """
        issues = detector.detect(text)
        rights_issues = [i for i in issues if i.issue == "Missing Data Subject Rights Information"]
        assert len(rights_issues) == 1
        assert rights_issues[0].severity == Severity.CRITICAL

    def test_no_issue_when_rights_disclosed(self) -> None:
        """Should not flag when data subject rights are disclosed."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        Your Rights:
        - Right to access your personal data
        - Right to rectification
        - Right to erasure
        - Right to data portability
        """
        issues = detector.detect(text)
        rights_issues = [i for i in issues if i.issue == "Missing Data Subject Rights Information"]
        assert len(rights_issues) == 0

    def test_accepts_various_rights_phrases(self) -> None:
        """Should accept various ways of expressing data subject rights."""
        detector = PrivacyPolicyDetector()
        phrases = [
            "you have the right to access your data",
            "right to rectification of inaccurate information",
            "right to erasure (right to be forgotten)",
            "right to data portability",
            "you may request deletion of your data",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            rights_issues = [i for i in issues if i.issue == "Missing Data Subject Rights Information"]
            assert len(rights_issues) == 0, f"Should accept: {phrase}"


class TestPP005NoSupervisoryAuthorityContact:
    """Tests for pp_005: No Supervisory Authority Contact Information."""

    def test_detects_missing_supervisory_authority_info(self) -> None:
        """Should detect when supervisory authority info is missing."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        You can contact us about privacy concerns.
        Email: privacy@company.com
        """
        issues = detector.detect(text)
        authority_issues = [i for i in issues if i.issue == "No Supervisory Authority Contact Information"]
        assert len(authority_issues) == 1
        assert authority_issues[0].severity == Severity.MEDIUM

    def test_no_issue_when_supervisory_authority_mentioned(self) -> None:
        """Should not flag when supervisory authority is mentioned."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        You have the right to lodge a complaint with a supervisory authority.
        Contact the Data Protection Authority in your jurisdiction.
        """
        issues = detector.detect(text)
        authority_issues = [i for i in issues if i.issue == "No Supervisory Authority Contact Information"]
        assert len(authority_issues) == 0

    def test_accepts_various_authority_phrases(self) -> None:
        """Should accept various ways of mentioning supervisory authority."""
        detector = PrivacyPolicyDetector()
        phrases = [
            "lodge a complaint with the supervisory authority",
            "contact the data protection authority",
            "Information Commissioner's Office (ICO)",
            "CNIL (Commission Nationale de l'Informatique)",
            "complaint to your local DPA",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            authority_issues = [i for i in issues if i.issue == "No Supervisory Authority Contact Information"]
            assert len(authority_issues) == 0, f"Should accept: {phrase}"


class TestPP006NoLegalBasisSpecified:
    """Tests for pp_006: No Legal Basis Specified for Processing."""

    def test_detects_missing_legal_basis(self) -> None:
        """Should detect when legal basis for processing is not specified."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        We process your personal data for marketing.
        Data is used to improve our services.
        """
        issues = detector.detect(text)
        basis_issues = [i for i in issues if i.issue == "No Legal Basis Specified for Processing"]
        assert len(basis_issues) == 1
        assert basis_issues[0].severity == Severity.HIGH

    def test_no_issue_when_legal_basis_specified(self) -> None:
        """Should not flag when legal basis is specified."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        Legal Basis: We process your data based on your consent (Art. 6(1)(a) GDPR).
        """
        issues = detector.detect(text)
        basis_issues = [i for i in issues if i.issue == "No Legal Basis Specified for Processing"]
        assert len(basis_issues) == 0

    def test_accepts_various_legal_basis_phrases(self) -> None:
        """Should accept various ways of expressing legal basis."""
        detector = PrivacyPolicyDetector()
        phrases = [
            "legal basis for processing is consent",
            "we rely on legitimate interests",
            "processing is necessary for contract performance",
            "based on your consent",
            "legal ground: contractual necessity",
            "Article 6(1)(b) GDPR",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            basis_issues = [i for i in issues if i.issue == "No Legal Basis Specified for Processing"]
            assert len(basis_issues) == 0, f"Should accept: {phrase}"


class TestPP007NoDPOContactInformation:
    """Tests for pp_007: No DPO Contact Information."""

    def test_detects_missing_dpo_contact(self) -> None:
        """Should detect when DPO contact is missing."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        Company XYZ collects your data.
        Contact us at info@company.com.
        """
        issues = detector.detect(text)
        dpo_issues = [i for i in issues if i.issue == "No DPO Contact Information"]
        assert len(dpo_issues) == 1
        assert dpo_issues[0].severity == Severity.MEDIUM

    def test_no_issue_when_dpo_contact_provided(self) -> None:
        """Should not flag when DPO contact is provided."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        Our Data Protection Officer can be contacted at dpo@company.com.
        """
        issues = detector.detect(text)
        dpo_issues = [i for i in issues if i.issue == "No DPO Contact Information"]
        assert len(dpo_issues) == 0

    def test_accepts_various_dpo_phrases(self) -> None:
        """Should accept various ways of providing DPO contact."""
        detector = PrivacyPolicyDetector()
        phrases = [
            "Data Protection Officer: dpo@example.com",
            "contact our DPO at",
            "privacy officer can be reached",
            "DPO email: privacy@company.com",
            "our designated data protection representative",
        ]
        for phrase in phrases:
            issues = detector.detect(phrase)
            dpo_issues = [i for i in issues if i.issue == "No DPO Contact Information"]
            assert len(dpo_issues) == 0, f"Should accept: {phrase}"


class TestPP008UnlimitedDataRetentionClaims:
    """Tests for pp_008: Unlimited Data Retention Claims (presence rule)."""

    def test_detects_indefinite_retention(self) -> None:
        """Should detect claims of indefinite data retention."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        We may retain your data indefinitely for business purposes.
        """
        issues = detector.detect(text)
        unlimited_issues = [i for i in issues if i.issue == "Unlimited Data Retention Claims"]
        assert len(unlimited_issues) >= 1
        assert unlimited_issues[0].severity == Severity.HIGH

    def test_detects_forever_retention(self) -> None:
        """Should detect 'forever' retention claims."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        Your account data will be stored forever.
        """
        issues = detector.detect(text)
        unlimited_issues = [i for i in issues if i.issue == "Unlimited Data Retention Claims"]
        assert len(unlimited_issues) == 1

    def test_detects_perpetual_retention(self) -> None:
        """Should detect perpetual retention claims."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        We retain data in perpetuity for analytics.
        """
        issues = detector.detect(text)
        unlimited_issues = [i for i in issues if i.issue == "Unlimited Data Retention Claims"]
        assert len(unlimited_issues) == 1

    def test_no_issue_for_limited_retention(self) -> None:
        """Should not flag when retention is limited."""
        detector = PrivacyPolicyDetector()
        text = """
        Privacy Policy

        We retain your data for 3 years after account closure.
        """
        issues = detector.detect(text)
        unlimited_issues = [i for i in issues if i.issue == "Unlimited Data Retention Claims"]
        assert len(unlimited_issues) == 0

    def test_detects_unlimited_phrases(self) -> None:
        """Should detect various unlimited retention phrases."""
        detector = PrivacyPolicyDetector()
        problematic_phrases = [
            "retained indefinitely",
            "stored forever",
            "kept in perpetuity",
            "no limit on retention",
            "unlimited storage period",
        ]
        for phrase in problematic_phrases:
            issues = detector.detect(phrase)
            unlimited_issues = [i for i in issues if i.issue == "Unlimited Data Retention Claims"]
            assert len(unlimited_issues) >= 1, f"Should flag: {phrase}"


class TestPrivacyPolicyDetectorLineNumbers:
    """Tests for line number tracking in detected issues."""

    def test_returns_correct_line_number(self) -> None:
        """Should return the correct line number for detected issues."""
        detector = PrivacyPolicyDetector()
        text = """Line 1
Line 2
Line 3
We retain data indefinitely.
Line 5"""
        issues = detector.detect(text)
        unlimited_issues = [i for i in issues if i.issue == "Unlimited Data Retention Claims"]
        assert len(unlimited_issues) == 1
        assert unlimited_issues[0].line_number == 4


class TestPrivacyPolicyDetectorMultipleIssues:
    """Tests for detecting multiple issues in a single document."""

    def test_detects_multiple_issues(self) -> None:
        """Should detect multiple compliance issues in one document."""
        detector = PrivacyPolicyDetector()
        non_compliant_text = """
        Privacy Policy

        We collect your data and use it.
        """
        issues = detector.detect(non_compliant_text)
        # Should find multiple absence issues
        assert len(issues) >= 5  # At least 5 different issues expected

    def test_categorizes_issues_correctly(self) -> None:
        """All detected issues should have 'privacy_policy' category."""
        detector = PrivacyPolicyDetector()
        text = "We collect data."
        issues = detector.detect(text)
        for issue in issues:
            assert issue.category == "privacy_policy"
