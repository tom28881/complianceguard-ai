"""Unit tests for BaseDetector - the common detector logic.

Tests written BEFORE implementation (TDD - Red Phase).
Based on rule schema from ARCHITECTURE.md section 6.
"""

import json
from pathlib import Path
from typing import Any

import pytest

from src.core.models import Severity


# These imports will fail initially (Red Phase) - that's expected!
# After implementation, they should work.
class TestBaseDetectorImports:
    """Test that BaseDetector can be imported."""

    def test_base_detector_can_be_imported(self) -> None:
        """BaseDetector should be importable from base module."""
        from src.core.detectors.base import BaseDetector

        assert BaseDetector is not None

    def test_rule_load_error_can_be_imported(self) -> None:
        """RuleLoadError should be importable."""
        from src.core.detectors.base import RuleLoadError

        assert RuleLoadError is not None


class TestBaseDetectorInitialization:
    """Test BaseDetector initialization and rule loading."""

    def test_init_with_valid_rules_file(self, tmp_path: Path) -> None:
        """BaseDetector should load rules from valid JSON file."""
        from src.core.detectors.base import BaseDetector

        rules_file = tmp_path / "rules.json"
        rules_file.write_text(
            json.dumps(
                {
                    "category": "test_cat",
                    "version": "1.0.0",
                    "rules": [],
                }
            )
        )

        detector = BaseDetector(rules_path=rules_file)
        assert detector.category == "test_cat"

    def test_init_with_missing_file_raises_error(self, tmp_path: Path) -> None:
        """BaseDetector should raise RuleLoadError for missing file."""
        from src.core.detectors.base import BaseDetector, RuleLoadError

        missing_path = tmp_path / "nonexistent.json"

        with pytest.raises(RuleLoadError, match="not found"):
            BaseDetector(rules_path=missing_path)

    def test_init_with_invalid_json_raises_error(self, tmp_path: Path) -> None:
        """BaseDetector should raise RuleLoadError for invalid JSON."""
        from src.core.detectors.base import BaseDetector, RuleLoadError

        rules_file = tmp_path / "invalid.json"
        rules_file.write_text("not valid json {{{")

        with pytest.raises(RuleLoadError, match="Invalid JSON"):
            BaseDetector(rules_path=rules_file)

    def test_init_with_missing_category_raises_error(self, tmp_path: Path) -> None:
        """BaseDetector should raise RuleLoadError if category is missing."""
        from src.core.detectors.base import BaseDetector, RuleLoadError

        rules_file = tmp_path / "no_category.json"
        rules_file.write_text(json.dumps({"version": "1.0", "rules": []}))

        with pytest.raises(RuleLoadError, match="category"):
            BaseDetector(rules_path=rules_file)

    def test_init_with_missing_rules_array_raises_error(self, tmp_path: Path) -> None:
        """BaseDetector should raise RuleLoadError if rules array is missing."""
        from src.core.detectors.base import BaseDetector, RuleLoadError

        rules_file = tmp_path / "no_rules.json"
        rules_file.write_text(json.dumps({"category": "test", "version": "1.0"}))

        with pytest.raises(RuleLoadError, match="rules"):
            BaseDetector(rules_path=rules_file)


class TestBaseDetectorCategoryProperty:
    """Test the category property."""

    def test_category_returns_correct_value(self, tmp_path: Path) -> None:
        """Category should return the category from loaded rules."""
        from src.core.detectors.base import BaseDetector

        rules_file = tmp_path / "rules.json"
        rules_file.write_text(
            json.dumps(
                {
                    "category": "ai_disclosure",
                    "version": "1.0.0",
                    "rules": [],
                }
            )
        )

        detector = BaseDetector(rules_path=rules_file)
        assert detector.category == "ai_disclosure"


class TestAbsenceDetection:
    """Test absence-type rule detection.

    Absence rules flag issues when:
    - Context patterns ARE found in text
    - Required phrases are NOT found in text
    """

    @pytest.fixture
    def detector_with_absence_rule(self, tmp_path: Path) -> Any:
        """Create detector with absence rule for testing."""
        from src.core.detectors.base import BaseDetector

        rules_file = tmp_path / "absence_rules.json"
        rules_file.write_text(
            json.dumps(
                {
                    "category": "test_absence",
                    "version": "1.0.0",
                    "rules": [
                        {
                            "id": "abs_001",
                            "name": "Missing Human Review Option",
                            "description": "AI decisions need human review",
                            "severity": "critical",
                            "type": "absence",
                            "context_patterns": [
                                "artificial intelligence",
                                "AI system",
                                "automated decision",
                            ],
                            "required_phrases": [
                                "human review",
                                "manual review",
                                "appeal",
                            ],
                            "suggestion": "Add human review option.",
                        }
                    ],
                }
            )
        )
        return BaseDetector(rules_path=rules_file)

    def test_absence_rule_triggers_when_context_found_but_required_missing(
        self, detector_with_absence_rule: Any
    ) -> None:
        """Absence rule should trigger when context is found but required phrase missing."""
        # Text has context ("artificial intelligence") but NO required phrases
        text = "Our system uses artificial intelligence to make decisions about your loan."

        issues = detector_with_absence_rule.detect(text)

        assert len(issues) == 1
        assert issues[0].severity == Severity.CRITICAL
        assert issues[0].category == "test_absence"
        assert "human review" in issues[0].suggestion.lower()

    def test_absence_rule_does_not_trigger_when_required_present(
        self, detector_with_absence_rule: Any
    ) -> None:
        """Absence rule should NOT trigger when required phrase is present."""
        # Text has context AND required phrase
        text = """Our system uses artificial intelligence to make decisions.
        You may request human review of any automated decision."""

        issues = detector_with_absence_rule.detect(text)

        assert len(issues) == 0

    def test_absence_rule_does_not_trigger_when_no_context(
        self, detector_with_absence_rule: Any
    ) -> None:
        """Absence rule should NOT trigger when context is not found."""
        # Text has NO context patterns
        text = "This is a simple document without any AI-related content."

        issues = detector_with_absence_rule.detect(text)

        assert len(issues) == 0

    def test_absence_rule_case_insensitive(
        self, detector_with_absence_rule: Any
    ) -> None:
        """Absence rule matching should be case-insensitive."""
        # Context in different case
        text = "We use ARTIFICIAL INTELLIGENCE for processing."

        issues = detector_with_absence_rule.detect(text)

        assert len(issues) == 1


class TestPresenceDetection:
    """Test presence-type rule detection.

    Presence rules flag issues when problematic patterns ARE found.
    """

    @pytest.fixture
    def detector_with_presence_rule(self, tmp_path: Path) -> Any:
        """Create detector with presence rule for testing."""
        from src.core.detectors.base import BaseDetector

        rules_file = tmp_path / "presence_rules.json"
        rules_file.write_text(
            json.dumps(
                {
                    "category": "test_presence",
                    "version": "1.0.0",
                    "rules": [
                        {
                            "id": "pres_001",
                            "name": "Problematic Data Sharing",
                            "description": "Dangerous data sharing language",
                            "severity": "high",
                            "type": "presence",
                            "patterns": [
                                "share your data without notice",
                                "unlimited access to your information",
                                "irrevocable consent",
                            ],
                            "suggestion": "Remove or clarify this language.",
                        }
                    ],
                }
            )
        )
        return BaseDetector(rules_path=rules_file)

    def test_presence_rule_triggers_when_pattern_found(
        self, detector_with_presence_rule: Any
    ) -> None:
        """Presence rule should trigger when problematic pattern is found."""
        text = "By agreeing, you grant us unlimited access to your information."

        issues = detector_with_presence_rule.detect(text)

        assert len(issues) == 1
        assert issues[0].severity == Severity.HIGH
        assert issues[0].category == "test_presence"

    def test_presence_rule_captures_text_match(
        self, detector_with_presence_rule: Any
    ) -> None:
        """Presence rule should capture the matched text."""
        text = "We may share your data without notice at any time."

        issues = detector_with_presence_rule.detect(text)

        assert len(issues) == 1
        assert issues[0].text_match is not None
        assert "share your data without notice" in issues[0].text_match.lower()

    def test_presence_rule_does_not_trigger_when_pattern_absent(
        self, detector_with_presence_rule: Any
    ) -> None:
        """Presence rule should NOT trigger when pattern is not found."""
        text = "We protect your privacy and only share data with your explicit consent."

        issues = detector_with_presence_rule.detect(text)

        assert len(issues) == 0

    def test_presence_rule_case_insensitive(
        self, detector_with_presence_rule: Any
    ) -> None:
        """Presence rule matching should be case-insensitive."""
        text = "You grant IRREVOCABLE CONSENT by using this service."

        issues = detector_with_presence_rule.detect(text)

        assert len(issues) == 1


class TestStructureDetection:
    """Test structure-type rule detection.

    Structure rules check for required sections in documents.
    """

    @pytest.fixture
    def detector_with_structure_rule(self, tmp_path: Path) -> Any:
        """Create detector with structure rule for testing."""
        from src.core.detectors.base import BaseDetector

        rules_file = tmp_path / "structure_rules.json"
        rules_file.write_text(
            json.dumps(
                {
                    "category": "test_structure",
                    "version": "1.0.0",
                    "rules": [
                        {
                            "id": "struct_001",
                            "name": "Missing Required Sections",
                            "description": "Privacy policy must have these sections",
                            "severity": "medium",
                            "type": "structure",
                            "required_sections": [
                                "Data Collection",
                                "Data Usage",
                                "Contact Information",
                            ],
                            "suggestion": "Add the missing sections.",
                        }
                    ],
                }
            )
        )
        return BaseDetector(rules_path=rules_file)

    def test_structure_rule_triggers_for_each_missing_section(
        self, detector_with_structure_rule: Any
    ) -> None:
        """Structure rule should create issue for each missing section."""
        # Document with no required sections
        text = "This is a privacy policy without proper sections."

        issues = detector_with_structure_rule.detect(text)

        # Should flag all 3 missing sections
        assert len(issues) == 3
        for issue in issues:
            assert issue.severity == Severity.MEDIUM

    def test_structure_rule_does_not_trigger_for_present_section(
        self, detector_with_structure_rule: Any
    ) -> None:
        """Structure rule should NOT trigger for sections that are present."""
        text = """
        # Privacy Policy

        ## Data Collection
        We collect the following data...

        ## Data Usage
        We use your data for...

        ## Contact Information
        Contact us at privacy@example.com
        """

        issues = detector_with_structure_rule.detect(text)

        assert len(issues) == 0

    def test_structure_rule_partial_sections(
        self, detector_with_structure_rule: Any
    ) -> None:
        """Structure rule should only flag actually missing sections."""
        text = """
        ## Data Collection
        We collect data.

        ## Some Other Section
        Other content.
        """

        issues = detector_with_structure_rule.detect(text)

        # Should flag 2 missing sections (Data Usage, Contact Information)
        assert len(issues) == 2


class TestMultipleRules:
    """Test detector with multiple rules of different types."""

    @pytest.fixture
    def detector_with_mixed_rules(self, tmp_path: Path) -> Any:
        """Create detector with multiple rule types."""
        from src.core.detectors.base import BaseDetector

        rules_file = tmp_path / "mixed_rules.json"
        rules_file.write_text(
            json.dumps(
                {
                    "category": "mixed_test",
                    "version": "1.0.0",
                    "rules": [
                        {
                            "id": "mix_001",
                            "name": "Absence Rule",
                            "description": "Test absence",
                            "severity": "high",
                            "type": "absence",
                            "context_patterns": ["automated processing"],
                            "required_phrases": ["opt out"],
                            "suggestion": "Add opt out.",
                        },
                        {
                            "id": "mix_002",
                            "name": "Presence Rule",
                            "description": "Test presence",
                            "severity": "low",
                            "type": "presence",
                            "patterns": ["sell your data"],
                            "suggestion": "Remove this.",
                        },
                    ],
                }
            )
        )
        return BaseDetector(rules_path=rules_file)

    def test_multiple_rules_can_all_trigger(
        self, detector_with_mixed_rules: Any
    ) -> None:
        """Multiple rules should be able to trigger in same analysis."""
        # Text that triggers both rules
        text = """
        We use automated processing of your information.
        We may sell your data to partners.
        """

        issues = detector_with_mixed_rules.detect(text)

        assert len(issues) == 2
        severities = {issue.severity for issue in issues}
        assert Severity.HIGH in severities
        assert Severity.LOW in severities


class TestLineNumberTracking:
    """Test that issues include line numbers where applicable."""

    def test_presence_issue_includes_line_number(self, tmp_path: Path) -> None:
        """Presence issues should include line number of match."""
        from src.core.detectors.base import BaseDetector

        rules_file = tmp_path / "rules.json"
        rules_file.write_text(
            json.dumps(
                {
                    "category": "line_test",
                    "version": "1.0.0",
                    "rules": [
                        {
                            "id": "line_001",
                            "name": "Bad Pattern",
                            "description": "Test",
                            "severity": "medium",
                            "type": "presence",
                            "patterns": ["problematic phrase"],
                            "suggestion": "Fix it.",
                        }
                    ],
                }
            )
        )

        detector = BaseDetector(rules_path=rules_file)
        text = """Line one content.
Line two content.
This line has problematic phrase here.
Line four content."""

        issues = detector.detect(text)

        assert len(issues) == 1
        assert issues[0].line_number == 3


class TestIssueOutput:
    """Test that ComplianceIssue objects are properly formed."""

    def test_issue_has_all_required_fields(self, tmp_path: Path) -> None:
        """Each issue should have all required ComplianceIssue fields."""
        from src.core.detectors.base import BaseDetector

        rules_file = tmp_path / "rules.json"
        rules_file.write_text(
            json.dumps(
                {
                    "category": "output_test",
                    "version": "1.0.0",
                    "rules": [
                        {
                            "id": "out_001",
                            "name": "Test Rule",
                            "description": "Testing output",
                            "severity": "critical",
                            "type": "presence",
                            "patterns": ["test pattern"],
                            "suggestion": "Test suggestion.",
                        }
                    ],
                }
            )
        )

        detector = BaseDetector(rules_path=rules_file)
        issues = detector.detect("This has test pattern in it.")

        assert len(issues) == 1
        issue = issues[0]

        # Check all required fields
        assert issue.category == "output_test"
        assert issue.severity == Severity.CRITICAL
        assert isinstance(issue.issue, str)
        assert len(issue.issue) > 0
        assert issue.suggestion == "Test suggestion."


class TestProtocolCompliance:
    """Test that BaseDetector conforms to ComplianceDetector protocol."""

    def test_detector_satisfies_protocol(self, tmp_path: Path) -> None:
        """BaseDetector should satisfy ComplianceDetector protocol."""
        from src.core.detectors.base import BaseDetector

        rules_file = tmp_path / "rules.json"
        rules_file.write_text(
            json.dumps(
                {
                    "category": "protocol_test",
                    "version": "1.0.0",
                    "rules": [],
                }
            )
        )

        detector = BaseDetector(rules_path=rules_file)

        # Protocol requires category property and detect method
        assert hasattr(detector, "category")
        assert callable(getattr(detector, "detect", None))

        # Verify return types
        assert isinstance(detector.category, str)
        result = detector.detect("test")
        assert isinstance(result, list)


class TestEmptyText:
    """Test handling of empty or whitespace-only text."""

    def test_empty_text_returns_no_issues(self, tmp_path: Path) -> None:
        """Empty text should return empty issue list."""
        from src.core.detectors.base import BaseDetector

        rules_file = tmp_path / "rules.json"
        rules_file.write_text(
            json.dumps(
                {
                    "category": "empty_test",
                    "version": "1.0.0",
                    "rules": [
                        {
                            "id": "e_001",
                            "name": "Test",
                            "description": "Test",
                            "severity": "low",
                            "type": "presence",
                            "patterns": ["test"],
                            "suggestion": "Fix.",
                        }
                    ],
                }
            )
        )

        detector = BaseDetector(rules_path=rules_file)

        assert detector.detect("") == []
        assert detector.detect("   ") == []
        assert detector.detect("\n\n") == []
