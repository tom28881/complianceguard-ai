"""Unit tests for AIDisclosureDetector.

TDD Red Phase - Tests written BEFORE implementation.
Tests cover all 8 rules defined in data/compliance_rules/ai_disclosure.json.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from src.core.models import Severity

if TYPE_CHECKING:
    from src.core.detectors.ai_disclosure import AIDisclosureDetector


class TestAIDisclosureDetectorImports:
    """Test that AIDisclosureDetector can be imported."""

    def test_ai_disclosure_detector_can_be_imported(self) -> None:
        """AIDisclosureDetector should be importable."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        assert AIDisclosureDetector is not None

    def test_detector_inherits_from_base(self) -> None:
        """AIDisclosureDetector should inherit from BaseDetector."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector
        from src.core.detectors.base import BaseDetector

        assert issubclass(AIDisclosureDetector, BaseDetector)


class TestAIDisclosureDetectorInitialization:
    """Test AIDisclosureDetector initialization."""

    def test_detector_initializes_without_arguments(self) -> None:
        """AIDisclosureDetector should initialize with default rules path."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        detector = AIDisclosureDetector()
        assert detector is not None

    def test_detector_has_correct_category(self) -> None:
        """AIDisclosureDetector should have 'ai_disclosure' category."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        detector = AIDisclosureDetector()
        assert detector.category == "ai_disclosure"

    def test_detector_can_use_custom_rules_path(self, tmp_path: Path) -> None:
        """AIDisclosureDetector should accept custom rules path."""
        import json

        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        custom_rules = tmp_path / "custom_rules.json"
        custom_rules.write_text(
            json.dumps(
                {
                    "category": "custom_ai",
                    "version": "1.0.0",
                    "rules": [],
                }
            )
        )

        detector = AIDisclosureDetector(rules_path=custom_rules)
        assert detector.category == "custom_ai"


class TestAI001MissingAIUsageDisclosure:
    """Test rule ai_001: Missing AI Usage Disclosure.

    Triggers when document mentions AI but doesn't clearly disclose its use.
    """

    @pytest.fixture
    def detector(self) -> AIDisclosureDetector:
        """Create AIDisclosureDetector with default rules."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        return AIDisclosureDetector()

    def test_triggers_when_ai_mentioned_but_not_disclosed(self, detector: AIDisclosureDetector) -> None:
        """Should flag when 'artificial intelligence' is mentioned without disclosure."""
        text = """
        Our platform leverages artificial intelligence to process applications.
        We ensure fast and efficient processing.
        """

        issues = detector.detect(text)

        # Should detect missing disclosure
        ai_001_issues = [i for i in issues if "Missing AI Usage Disclosure" in i.issue]
        assert len(ai_001_issues) >= 1
        assert ai_001_issues[0].severity == Severity.HIGH

    def test_no_trigger_when_ai_properly_disclosed(self, detector: AIDisclosureDetector) -> None:
        """Should NOT flag when AI use is properly disclosed."""
        text = """
        Our platform uses artificial intelligence to process applications.
        AI is used to analyze documents and provide recommendations.
        """

        issues = detector.detect(text)

        ai_001_issues = [i for i in issues if "Missing AI Usage Disclosure" in i.issue]
        assert len(ai_001_issues) == 0

    def test_no_trigger_when_no_ai_context(self, detector: AIDisclosureDetector) -> None:
        """Should NOT flag when document doesn't mention AI."""
        text = """
        Our platform processes applications manually.
        Our team reviews each submission carefully.
        """

        issues = detector.detect(text)

        ai_001_issues = [i for i in issues if "Missing AI Usage Disclosure" in i.issue]
        assert len(ai_001_issues) == 0


class TestAI002NoHumanReviewOption:
    """Test rule ai_002: No Human Review Option for AI Decisions.

    This is CRITICAL severity - GDPR Article 22 requirement.
    """

    @pytest.fixture
    def detector(self) -> AIDisclosureDetector:
        """Create AIDisclosureDetector with default rules."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        return AIDisclosureDetector()

    def test_triggers_when_automated_decision_without_human_review(self, detector: AIDisclosureDetector) -> None:
        """Should flag automated decisions without human review option."""
        text = """
        Your loan application will be processed by our automated decision system.
        The algorithm decides whether to approve or reject your application.
        """

        issues = detector.detect(text)

        ai_002_issues = [i for i in issues if "Human Review" in i.issue]
        assert len(ai_002_issues) >= 1
        assert ai_002_issues[0].severity == Severity.CRITICAL

    def test_no_trigger_when_human_review_offered(self, detector: AIDisclosureDetector) -> None:
        """Should NOT flag when human review is offered."""
        text = """
        Your loan application will be processed by our automated decision system.
        You may request human review of any automated decision at any time.
        """

        issues = detector.detect(text)

        ai_002_issues = [i for i in issues if "Human Review" in i.issue]
        assert len(ai_002_issues) == 0


class TestAI003NoExplanationOfAILogic:
    """Test rule ai_003: No Explanation of AI Logic."""

    @pytest.fixture
    def detector(self) -> AIDisclosureDetector:
        """Create AIDisclosureDetector with default rules."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        return AIDisclosureDetector()

    def test_triggers_when_ai_logic_not_explained(self, detector: AIDisclosureDetector) -> None:
        """Should flag AI system without explanation of how it works."""
        text = """
        Our AI system evaluates your application.
        The algorithm processes your data.
        """

        issues = detector.detect(text)

        ai_003_issues = [i for i in issues if "Explanation" in i.issue or "Logic" in i.issue]
        assert len(ai_003_issues) >= 1
        assert ai_003_issues[0].severity == Severity.MEDIUM

    def test_no_trigger_when_logic_explained(self, detector: AIDisclosureDetector) -> None:
        """Should NOT flag when AI logic is explained."""
        text = """
        Our AI system evaluates your application.
        The decision criteria include your credit history and income level.
        The algorithm considers factors such as employment status.
        """

        issues = detector.detect(text)

        ai_003_issues = [i for i in issues if "Explanation" in i.issue or "Logic" in i.issue]
        assert len(ai_003_issues) == 0


class TestAI004DeceptiveAITransparencyClaims:
    """Test rule ai_004: Deceptive AI Transparency Claims.

    Presence rule - flags problematic claims about AI.
    """

    @pytest.fixture
    def detector(self) -> AIDisclosureDetector:
        """Create AIDisclosureDetector with default rules."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        return AIDisclosureDetector()

    def test_triggers_on_unbiased_ai_claim(self, detector: AIDisclosureDetector) -> None:
        """Should flag claims of 'unbiased AI system'."""
        text = "Our unbiased AI system ensures fair treatment for all applicants."

        issues = detector.detect(text)

        ai_004_issues = [i for i in issues if "Deceptive" in i.issue or "Claims" in i.issue]
        assert len(ai_004_issues) >= 1
        assert ai_004_issues[0].severity == Severity.HIGH
        assert ai_004_issues[0].text_match is not None

    def test_triggers_on_perfect_accuracy_claim(self, detector: AIDisclosureDetector) -> None:
        """Should flag claims of 'perfect accuracy'."""
        text = "Our AI achieves perfect accuracy in fraud detection."

        issues = detector.detect(text)

        ai_004_issues = [i for i in issues if "Deceptive" in i.issue or "Claims" in i.issue]
        assert len(ai_004_issues) >= 1

    def test_no_trigger_on_honest_claims(self, detector: AIDisclosureDetector) -> None:
        """Should NOT flag honest, qualified claims."""
        text = """
        Our AI system achieves 95% accuracy in fraud detection.
        While highly accurate, the system may occasionally make errors.
        """

        issues = detector.detect(text)

        ai_004_issues = [i for i in issues if "Deceptive" in i.issue or "Claims" in i.issue]
        assert len(ai_004_issues) == 0


class TestAI005HiddenAutomatedProfiling:
    """Test rule ai_005: Hidden Automated Profiling."""

    @pytest.fixture
    def detector(self) -> AIDisclosureDetector:
        """Create AIDisclosureDetector with default rules."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        return AIDisclosureDetector()

    def test_triggers_when_profiling_not_disclosed(self, detector: AIDisclosureDetector) -> None:
        """Should flag profiling activities without disclosure."""
        text = """
        We analyze your preferences to provide personalization.
        Our system tracks your behavior for better recommendations.
        """

        issues = detector.detect(text)

        ai_005_issues = [i for i in issues if "Profiling" in i.issue]
        assert len(ai_005_issues) >= 1
        assert ai_005_issues[0].severity == Severity.CRITICAL

    def test_no_trigger_when_profiling_disclosed(self, detector: AIDisclosureDetector) -> None:
        """Should NOT flag when profiling is properly disclosed."""
        text = """
        We create a profile about you based on your browsing history.
        Automated profiling is used to personalize your experience.
        Your profile includes your interests and preferences.
        """

        issues = detector.detect(text)

        ai_005_issues = [i for i in issues if "Profiling" in i.issue]
        assert len(ai_005_issues) == 0


class TestAI006NoAIDataSourcesDisclosure:
    """Test rule ai_006: No AI Data Sources Disclosure."""

    @pytest.fixture
    def detector(self) -> AIDisclosureDetector:
        """Create AIDisclosureDetector with default rules."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        return AIDisclosureDetector()

    def test_triggers_when_ai_data_sources_not_disclosed(self, detector: AIDisclosureDetector) -> None:
        """Should flag AI analysis without disclosing data sources."""
        text = """
        Our algorithm processes your application.
        AI analyzes the information to make recommendations.
        """

        issues = detector.detect(text)

        # This should trigger as there's no disclosure of what data is used
        assert any(i.severity == Severity.MEDIUM for i in issues)

    def test_no_trigger_when_data_sources_disclosed(self, detector: AIDisclosureDetector) -> None:
        """Should NOT flag when data sources are disclosed."""
        text = """
        Our algorithm processes your application.
        AI analyzes your credit history, income, and employment status.
        The system uses the following data: your profile and transaction history.
        """

        issues = detector.detect(text)

        ai_006_issues = [i for i in issues if "Data Sources" in i.issue]
        assert len(ai_006_issues) == 0


class TestAI007UnlimitedAIDecisionScope:
    """Test rule ai_007: Unlimited AI Decision Scope.

    Presence rule - flags problematic language about AI authority.
    """

    @pytest.fixture
    def detector(self) -> AIDisclosureDetector:
        """Create AIDisclosureDetector with default rules."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        return AIDisclosureDetector()

    def test_triggers_on_final_decision_language(self, detector: AIDisclosureDetector) -> None:
        """Should flag 'AI has final say' type language."""
        text = "The algorithm's decision is final and cannot be appealed."

        issues = detector.detect(text)

        ai_007_issues = [i for i in issues if "Unlimited" in i.issue or "Scope" in i.issue or "final" in i.issue.lower()]
        assert len(ai_007_issues) >= 1
        assert ai_007_issues[0].severity == Severity.HIGH

    def test_triggers_on_no_appeal_language(self, detector: AIDisclosureDetector) -> None:
        """Should flag 'no appeal possible' language."""
        text = "Once the automated decision is made, no appeal possible."

        issues = detector.detect(text)

        assert any("no appeal possible" in (i.text_match or "").lower() for i in issues)

    def test_no_trigger_on_appropriate_language(self, detector: AIDisclosureDetector) -> None:
        """Should NOT flag appropriate decision language."""
        text = """
        The AI provides a recommendation which is reviewed by our team.
        You may appeal any decision through our support channel.
        """

        issues = detector.detect(text)

        ai_007_issues = [i for i in issues if "final" in i.issue.lower() or "irreversible" in i.issue.lower()]
        assert len(ai_007_issues) == 0


class TestAI008MissingImpactAssessment:
    """Test rule ai_008: Missing AI Impact Assessment Reference."""

    @pytest.fixture
    def detector(self) -> AIDisclosureDetector:
        """Create AIDisclosureDetector with default rules."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        return AIDisclosureDetector()

    def test_triggers_for_high_risk_ai_without_assessment(self, detector: AIDisclosureDetector) -> None:
        """Should flag high-risk AI without impact assessment reference."""
        text = """
        Our credit scoring system uses high-risk AI to evaluate applications.
        The system makes loan decisions based on multiple factors.
        """

        issues = detector.detect(text)

        ai_008_issues = [i for i in issues if "Impact" in i.issue or "Assessment" in i.issue]
        assert len(ai_008_issues) >= 1
        assert ai_008_issues[0].severity == Severity.LOW

    def test_no_trigger_when_assessment_referenced(self, detector: AIDisclosureDetector) -> None:
        """Should NOT flag when impact assessment is referenced."""
        text = """
        Our credit scoring system uses high-risk AI.
        This AI system has undergone risk assessment per EU AI Act requirements.
        Our compliance assessment ensures the system meets regulatory standards.
        """

        issues = detector.detect(text)

        ai_008_issues = [i for i in issues if "Impact" in i.issue or "Assessment" in i.issue]
        assert len(ai_008_issues) == 0


class TestMultipleRulesTrigger:
    """Test that multiple rules can trigger in the same document."""

    @pytest.fixture
    def detector(self) -> AIDisclosureDetector:
        """Create AIDisclosureDetector with default rules."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        return AIDisclosureDetector()

    def test_multiple_violations_detected(self, detector: AIDisclosureDetector) -> None:
        """Should detect multiple violations in a non-compliant document."""
        text = """
        Our unbiased AI system makes automated decisions about your loan application.
        The algorithm decides whether to approve or reject.
        The AI has final say and cannot be changed.
        We track your behavior for personalization.
        """

        issues = detector.detect(text)

        # Should detect multiple issues:
        # - ai_002: No human review for automated decision (critical)
        # - ai_004: Deceptive claims "unbiased AI" (high)
        # - ai_005: Hidden profiling "track your behavior" without disclosure (critical)
        # Note: ai_007 patterns like "no appeal possible" are not in this text
        # to avoid accidentally satisfying ai_002's required_phrases (which include "appeal")
        assert len(issues) >= 3

        # Check severity mix - we expect both CRITICAL and HIGH
        severities = [i.severity for i in issues]
        assert Severity.CRITICAL in severities
        assert Severity.HIGH in severities


class TestCategoryConsistency:
    """Test that all issues have correct category."""

    @pytest.fixture
    def detector(self) -> AIDisclosureDetector:
        """Create AIDisclosureDetector with default rules."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        return AIDisclosureDetector()

    def test_all_issues_have_ai_disclosure_category(self, detector: AIDisclosureDetector) -> None:
        """All detected issues should have 'ai_disclosure' category."""
        text = """
        Our unbiased AI system uses automated decision making.
        No appeal possible once the decision is made.
        """

        issues = detector.detect(text)

        assert len(issues) > 0
        for issue in issues:
            assert issue.category == "ai_disclosure"


class TestProtocolCompliance:
    """Test that AIDisclosureDetector satisfies ComplianceDetector protocol."""

    def test_detector_satisfies_protocol(self) -> None:
        """AIDisclosureDetector should implement ComplianceDetector protocol."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector
        from src.core.protocols import ComplianceDetector

        detector = AIDisclosureDetector()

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

        assert accepts_detector(detector) == "ai_disclosure"


class TestEmptyAndEdgeCases:
    """Test edge cases and empty inputs."""

    @pytest.fixture
    def detector(self) -> AIDisclosureDetector:
        """Create AIDisclosureDetector with default rules."""
        from src.core.detectors.ai_disclosure import AIDisclosureDetector

        return AIDisclosureDetector()

    def test_empty_text_returns_no_issues(self, detector: AIDisclosureDetector) -> None:
        """Empty text should return no issues."""
        assert detector.detect("") == []

    def test_whitespace_only_returns_no_issues(self, detector: AIDisclosureDetector) -> None:
        """Whitespace-only text should return no issues."""
        assert detector.detect("   \n\t  ") == []

    def test_irrelevant_text_returns_no_issues(self, detector: AIDisclosureDetector) -> None:
        """Text without AI content should return no issues."""
        text = """
        Our company provides excellent customer service.
        We have a team of dedicated professionals.
        Contact us at support@example.com.
        """
        assert detector.detect(text) == []

    def test_case_insensitive_detection(self, detector: AIDisclosureDetector) -> None:
        """Detection should be case-insensitive."""
        text = "Our ARTIFICIAL INTELLIGENCE system makes AUTOMATED DECISIONS."

        issues = detector.detect(text)

        # Should detect issues regardless of case
        assert len(issues) > 0
