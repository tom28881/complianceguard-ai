"""Unit tests for DataConsentDetector.

TDD Red Phase - Tests written BEFORE implementation.
Tests cover all 8 rules defined in data/compliance_rules/data_consent.json.

Rules based on GDPR requirements for data consent:
- dc_001: Missing Explicit Consent Language (HIGH)
- dc_002: Pre-ticked/Opt-out Only Patterns (CRITICAL)
- dc_003: No Withdrawal Rights Information (CRITICAL)
- dc_004: Bundled Consent (No Granularity) (HIGH)
- dc_005: No Processing Purposes Disclosed (HIGH)
- dc_006: No Legitimate Interest Documentation (MEDIUM)
- dc_007: Vague/Unlimited Processing Purposes (HIGH)
- dc_008: No Data Controller Identification (MEDIUM)
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from src.core.models import Severity

if TYPE_CHECKING:
    from src.core.detectors.data_consent import DataConsentDetector


class TestDataConsentDetectorImports:
    """Test that DataConsentDetector can be imported."""

    def test_data_consent_detector_can_be_imported(self) -> None:
        """DataConsentDetector should be importable."""
        from src.core.detectors.data_consent import DataConsentDetector

        assert DataConsentDetector is not None

    def test_detector_inherits_from_base(self) -> None:
        """DataConsentDetector should inherit from BaseDetector."""
        from src.core.detectors.base import BaseDetector
        from src.core.detectors.data_consent import DataConsentDetector

        assert issubclass(DataConsentDetector, BaseDetector)


class TestDataConsentDetectorInitialization:
    """Test DataConsentDetector initialization."""

    def test_detector_initializes_without_arguments(self) -> None:
        """DataConsentDetector should initialize with default rules path."""
        from src.core.detectors.data_consent import DataConsentDetector

        detector = DataConsentDetector()
        assert detector is not None

    def test_detector_has_correct_category(self) -> None:
        """DataConsentDetector should have 'data_consent' category."""
        from src.core.detectors.data_consent import DataConsentDetector

        detector = DataConsentDetector()
        assert detector.category == "data_consent"

    def test_detector_can_use_custom_rules_path(self, tmp_path: Path) -> None:
        """DataConsentDetector should accept custom rules path."""
        import json

        from src.core.detectors.data_consent import DataConsentDetector

        custom_rules = tmp_path / "custom_rules.json"
        custom_rules.write_text(
            json.dumps(
                {
                    "category": "custom_consent",
                    "version": "1.0.0",
                    "rules": [],
                }
            )
        )

        detector = DataConsentDetector(rules_path=custom_rules)
        assert detector.category == "custom_consent"


class TestDC001MissingExplicitConsentLanguage:
    """Test rule dc_001: Missing Explicit Consent Language.

    GDPR Art. 7 - consent must be "freely given, specific, informed, unambiguous".
    """

    @pytest.fixture
    def detector(self) -> DataConsentDetector:
        """Create DataConsentDetector with default rules."""
        from src.core.detectors.data_consent import DataConsentDetector

        return DataConsentDetector()

    def test_triggers_when_consent_mentioned_without_explicit_language(
        self, detector: DataConsentDetector
    ) -> None:
        """Should flag consent collection without explicit consent language."""
        text = """
        We collect your personal data to process your request.
        Your data will be used to provide our services.
        """

        issues = detector.detect(text)

        dc_001_issues = [i for i in issues if "Explicit Consent" in i.issue]
        assert len(dc_001_issues) >= 1
        assert dc_001_issues[0].severity == Severity.HIGH

    def test_no_trigger_when_explicit_consent_language_present(
        self, detector: DataConsentDetector
    ) -> None:
        """Should NOT flag when explicit consent language is present."""
        text = """
        We collect your personal data to process your request.
        By ticking this box, you freely give your consent to data processing.
        Your consent is specific to marketing communications.
        """

        issues = detector.detect(text)

        dc_001_issues = [i for i in issues if "Explicit Consent" in i.issue]
        assert len(dc_001_issues) == 0


class TestDC002PretickedOptOutOnly:
    """Test rule dc_002: Pre-ticked/Opt-out Only Patterns.

    GDPR prohibits pre-ticked boxes and opt-out only consent.
    """

    @pytest.fixture
    def detector(self) -> DataConsentDetector:
        """Create DataConsentDetector with default rules."""
        from src.core.detectors.data_consent import DataConsentDetector

        return DataConsentDetector()

    def test_triggers_on_preticked_box_language(
        self, detector: DataConsentDetector
    ) -> None:
        """Should flag pre-ticked consent boxes."""
        text = """
        Your consent preferences are pre-selected for your convenience.
        Uncheck the box if you do not want to receive marketing emails.
        """

        issues = detector.detect(text)

        dc_002_issues = [
            i for i in issues if "Pre-ticked" in i.issue or "Opt-out" in i.issue
        ]
        assert len(dc_002_issues) >= 1
        assert dc_002_issues[0].severity == Severity.CRITICAL
        assert dc_002_issues[0].text_match is not None

    def test_triggers_on_optout_only_language(
        self, detector: DataConsentDetector
    ) -> None:
        """Should flag opt-out only consent mechanisms."""
        text = """
        You will automatically receive promotional emails.
        To opt-out, click the unsubscribe link.
        """

        issues = detector.detect(text)

        dc_002_issues = [
            i
            for i in issues
            if "automatically receive" in (i.text_match or "").lower()
            or "opt-out" in (i.text_match or "").lower()
        ]
        assert len(dc_002_issues) >= 1

    def test_triggers_on_implied_consent(self, detector: DataConsentDetector) -> None:
        """Should flag implied consent language."""
        text = """
        By using this website, you consent to our data processing.
        Continued use implies acceptance of our terms.
        """

        issues = detector.detect(text)

        dc_002_issues = [
            i
            for i in issues
            if "implied" in i.issue.lower() or "using this" in (i.text_match or "").lower()
        ]
        assert len(dc_002_issues) >= 1

    def test_no_trigger_on_active_optin(self, detector: DataConsentDetector) -> None:
        """Should NOT flag active opt-in language."""
        text = """
        Please tick this box to receive marketing communications.
        You must actively consent to data processing.
        """

        issues = detector.detect(text)

        dc_002_issues = [
            i
            for i in issues
            if "Pre-ticked" in i.issue or "Opt-out Only" in i.issue
        ]
        assert len(dc_002_issues) == 0


class TestDC003NoWithdrawalRights:
    """Test rule dc_003: No Withdrawal Rights Information.

    GDPR Art. 7(3) - withdrawal must be "as easy as giving".
    """

    @pytest.fixture
    def detector(self) -> DataConsentDetector:
        """Create DataConsentDetector with default rules."""
        from src.core.detectors.data_consent import DataConsentDetector

        return DataConsentDetector()

    def test_triggers_when_consent_without_withdrawal_info(
        self, detector: DataConsentDetector
    ) -> None:
        """Should flag consent without withdrawal rights information."""
        text = """
        By providing your email, you consent to receive our newsletter.
        We will send you weekly updates about our products.
        """

        issues = detector.detect(text)

        dc_003_issues = [i for i in issues if "Withdrawal" in i.issue]
        assert len(dc_003_issues) >= 1
        assert dc_003_issues[0].severity == Severity.CRITICAL

    def test_no_trigger_when_withdrawal_info_present(
        self, detector: DataConsentDetector
    ) -> None:
        """Should NOT flag when withdrawal information is present."""
        text = """
        By providing your email, you consent to receive our newsletter.
        You can withdraw your consent at any time by clicking unsubscribe.
        Withdrawal is as easy as giving consent.
        """

        issues = detector.detect(text)

        dc_003_issues = [i for i in issues if "Withdrawal" in i.issue]
        assert len(dc_003_issues) == 0


class TestDC004BundledConsentNoGranularity:
    """Test rule dc_004: Bundled Consent (No Granularity).

    GDPR requires separate consent per purpose.
    """

    @pytest.fixture
    def detector(self) -> DataConsentDetector:
        """Create DataConsentDetector with default rules."""
        from src.core.detectors.data_consent import DataConsentDetector

        return DataConsentDetector()

    def test_triggers_on_bundled_consent(self, detector: DataConsentDetector) -> None:
        """Should flag bundled consent for multiple purposes."""
        text = """
        By signing up, you agree to all our terms and consent to all data processing.
        Check here to consent to marketing, analytics, and third-party sharing.
        """

        issues = detector.detect(text)

        dc_004_issues = [
            i for i in issues if "Bundled" in i.issue or "Granularity" in i.issue
        ]
        assert len(dc_004_issues) >= 1
        assert dc_004_issues[0].severity == Severity.HIGH

    def test_triggers_on_all_or_nothing_consent(
        self, detector: DataConsentDetector
    ) -> None:
        """Should flag all-or-nothing consent patterns."""
        text = """
        Accept all cookies to continue using this site.
        You must accept all terms to proceed.
        """

        issues = detector.detect(text)

        dc_004_issues = [i for i in issues if "accept all" in (i.text_match or "").lower()]
        assert len(dc_004_issues) >= 1

    def test_no_trigger_on_granular_consent(
        self, detector: DataConsentDetector
    ) -> None:
        """Should NOT flag granular consent options."""
        text = """
        Please select your preferences:
        [ ] I consent to receive marketing emails
        [ ] I consent to analytics tracking
        [ ] I consent to third-party data sharing
        """

        issues = detector.detect(text)

        dc_004_issues = [
            i for i in issues if "Bundled" in i.issue or "Granularity" in i.issue
        ]
        assert len(dc_004_issues) == 0


class TestDC005NoProcessingPurposesDisclosed:
    """Test rule dc_005: No Processing Purposes Disclosed.

    GDPR requires specific purpose disclosure.
    """

    @pytest.fixture
    def detector(self) -> DataConsentDetector:
        """Create DataConsentDetector with default rules."""
        from src.core.detectors.data_consent import DataConsentDetector

        return DataConsentDetector()

    def test_triggers_when_purposes_not_disclosed(
        self, detector: DataConsentDetector
    ) -> None:
        """Should flag data collection without purpose disclosure."""
        text = """
        We collect the following personal data: name, email, phone number.
        Your data is important to us.
        """

        issues = detector.detect(text)

        dc_005_issues = [i for i in issues if "Purpose" in i.issue]
        assert len(dc_005_issues) >= 1
        assert dc_005_issues[0].severity == Severity.HIGH

    def test_no_trigger_when_purposes_disclosed(
        self, detector: DataConsentDetector
    ) -> None:
        """Should NOT flag when processing purposes are disclosed."""
        text = """
        We collect the following personal data: name, email, phone number.
        This data is processed for the purpose of providing customer support.
        The processing purpose is to fulfill your order.
        """

        issues = detector.detect(text)

        dc_005_issues = [i for i in issues if "Purpose" in i.issue]
        assert len(dc_005_issues) == 0


class TestDC006NoLegitimateInterestDocumentation:
    """Test rule dc_006: No Legitimate Interest Documentation.

    If using LI basis, must document balancing test.
    """

    @pytest.fixture
    def detector(self) -> DataConsentDetector:
        """Create DataConsentDetector with default rules."""
        from src.core.detectors.data_consent import DataConsentDetector

        return DataConsentDetector()

    def test_triggers_when_li_claimed_without_documentation(
        self, detector: DataConsentDetector
    ) -> None:
        """Should flag legitimate interest claims without documentation."""
        text = """
        We process your data based on our legitimate interest.
        Our business needs require this processing.
        """

        issues = detector.detect(text)

        dc_006_issues = [i for i in issues if "Legitimate Interest" in i.issue]
        assert len(dc_006_issues) >= 1
        assert dc_006_issues[0].severity == Severity.MEDIUM

    def test_no_trigger_when_li_properly_documented(
        self, detector: DataConsentDetector
    ) -> None:
        """Should NOT flag when legitimate interest is properly documented."""
        text = """
        We process your data based on our legitimate interest.
        The legitimate interest assessment has been conducted.
        We have balanced our interests against your rights.
        """

        issues = detector.detect(text)

        dc_006_issues = [i for i in issues if "Legitimate Interest" in i.issue]
        assert len(dc_006_issues) == 0


class TestDC007VagueUnlimitedProcessingPurposes:
    """Test rule dc_007: Vague/Unlimited Processing Purposes.

    "Any purpose" or "as required" is non-compliant.
    """

    @pytest.fixture
    def detector(self) -> DataConsentDetector:
        """Create DataConsentDetector with default rules."""
        from src.core.detectors.data_consent import DataConsentDetector

        return DataConsentDetector()

    def test_triggers_on_any_purpose_language(
        self, detector: DataConsentDetector
    ) -> None:
        """Should flag 'any purpose' language."""
        text = """
        We may use your data for any purpose we see fit.
        Your information may be processed as required.
        """

        issues = detector.detect(text)

        dc_007_issues = [
            i for i in issues if "Vague" in i.issue or "Unlimited" in i.issue
        ]
        assert len(dc_007_issues) >= 1
        assert dc_007_issues[0].severity == Severity.HIGH
        assert dc_007_issues[0].text_match is not None

    def test_triggers_on_unspecified_purposes(
        self, detector: DataConsentDetector
    ) -> None:
        """Should flag unspecified purpose language."""
        text = """
        We reserve the right to use your data for various purposes.
        Data may be shared with various third parties.
        """

        issues = detector.detect(text)

        dc_007_issues = [i for i in issues if "various" in (i.text_match or "").lower()]
        assert len(dc_007_issues) >= 1

    def test_no_trigger_on_specific_purposes(
        self, detector: DataConsentDetector
    ) -> None:
        """Should NOT flag specific purpose language."""
        text = """
        We use your data specifically for order fulfillment.
        Your email is used only for account notifications.
        """

        issues = detector.detect(text)

        dc_007_issues = [
            i for i in issues if "Vague" in i.issue or "Unlimited" in i.issue
        ]
        assert len(dc_007_issues) == 0


class TestDC008NoDataControllerIdentification:
    """Test rule dc_008: No Data Controller Identification.

    GDPR requires controller identity disclosure.
    """

    @pytest.fixture
    def detector(self) -> DataConsentDetector:
        """Create DataConsentDetector with default rules."""
        from src.core.detectors.data_consent import DataConsentDetector

        return DataConsentDetector()

    def test_triggers_when_controller_not_identified(
        self, detector: DataConsentDetector
    ) -> None:
        """Should flag privacy policy without controller identification."""
        text = """
        Privacy Policy

        We collect and process your personal data.
        Your data is stored securely.
        """

        issues = detector.detect(text)

        dc_008_issues = [i for i in issues if "Controller" in i.issue]
        assert len(dc_008_issues) >= 1
        assert dc_008_issues[0].severity == Severity.MEDIUM

    def test_no_trigger_when_controller_identified(
        self, detector: DataConsentDetector
    ) -> None:
        """Should NOT flag when data controller is identified."""
        text = """
        Privacy Policy

        Data Controller: Acme Corporation Ltd.
        The controller of your personal data is Acme Corporation.
        Contact the data controller at privacy@acme.com.
        """

        issues = detector.detect(text)

        dc_008_issues = [i for i in issues if "Controller" in i.issue]
        assert len(dc_008_issues) == 0


class TestMultipleRulesTrigger:
    """Test that multiple rules can trigger in the same document."""

    @pytest.fixture
    def detector(self) -> DataConsentDetector:
        """Create DataConsentDetector with default rules."""
        from src.core.detectors.data_consent import DataConsentDetector

        return DataConsentDetector()

    def test_multiple_violations_detected(self, detector: DataConsentDetector) -> None:
        """Should detect multiple violations in a non-compliant document."""
        text = """
        By using this website, you consent to all our data processing.
        Your data may be used for any purpose we see fit.
        We process data based on our legitimate interest.
        You will automatically receive marketing emails.
        """

        issues = detector.detect(text)

        # Should detect multiple issues:
        # - dc_002: Pre-ticked/opt-out ("By using", "automatically receive")
        # - dc_004: Bundled consent ("consent to all")
        # - dc_006: LI without documentation
        # - dc_007: Vague purposes ("any purpose")
        assert len(issues) >= 3

        # Check severity mix
        severities = [i.severity for i in issues]
        assert Severity.CRITICAL in severities
        assert Severity.HIGH in severities


class TestCategoryConsistency:
    """Test that all issues have correct category."""

    @pytest.fixture
    def detector(self) -> DataConsentDetector:
        """Create DataConsentDetector with default rules."""
        from src.core.detectors.data_consent import DataConsentDetector

        return DataConsentDetector()

    def test_all_issues_have_data_consent_category(
        self, detector: DataConsentDetector
    ) -> None:
        """All detected issues should have 'data_consent' category."""
        text = """
        By using this site, you consent to all data processing.
        Your data may be used for any purpose.
        """

        issues = detector.detect(text)

        assert len(issues) > 0
        for issue in issues:
            assert issue.category == "data_consent"


class TestProtocolCompliance:
    """Test that DataConsentDetector satisfies ComplianceDetector protocol."""

    def test_detector_satisfies_protocol(self) -> None:
        """DataConsentDetector should implement ComplianceDetector protocol."""
        from src.core.detectors.data_consent import DataConsentDetector
        from src.core.protocols import ComplianceDetector

        detector = DataConsentDetector()

        # Protocol requires category property and detect method
        assert hasattr(detector, "category")
        assert callable(getattr(detector, "detect", None))
        assert isinstance(detector.category, str)

        # Check structural compatibility (duck typing)
        result = detector.detect("test text")
        assert isinstance(result, list)

        # Verify it can be used where ComplianceDetector is expected
        def accepts_detector(d: ComplianceDetector) -> str:
            return d.category

        assert accepts_detector(detector) == "data_consent"


class TestEmptyAndEdgeCases:
    """Test edge cases and empty inputs."""

    @pytest.fixture
    def detector(self) -> DataConsentDetector:
        """Create DataConsentDetector with default rules."""
        from src.core.detectors.data_consent import DataConsentDetector

        return DataConsentDetector()

    def test_empty_text_returns_no_issues(self, detector: DataConsentDetector) -> None:
        """Empty text should return no issues."""
        assert detector.detect("") == []

    def test_whitespace_only_returns_no_issues(
        self, detector: DataConsentDetector
    ) -> None:
        """Whitespace-only text should return no issues."""
        assert detector.detect("   \n\t  ") == []

    def test_irrelevant_text_returns_no_issues(
        self, detector: DataConsentDetector
    ) -> None:
        """Text without consent-related content should return no issues."""
        text = """
        Welcome to our company blog.
        Here are the latest news about technology.
        Contact us at hello@example.com.
        """
        assert detector.detect(text) == []

    def test_case_insensitive_detection(self, detector: DataConsentDetector) -> None:
        """Detection should be case-insensitive."""
        text = "BY USING THIS WEBSITE, YOU CONSENT TO ALL DATA PROCESSING."

        issues = detector.detect(text)

        # Should detect issues regardless of case
        assert len(issues) > 0
