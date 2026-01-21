"""Base detector with common detection logic for all compliance detectors.

This module provides the BaseDetector class which implements the
ComplianceDetector protocol and provides shared functionality for
rule-based compliance detection.

Rule Types:
    - absence: Flag if required phrases are missing when context patterns are found
    - presence: Flag if problematic patterns are found
    - structure: Check for required sections in documents
"""

import json
import logging
import re
from pathlib import Path
from typing import Any

from src.core.models import ComplianceIssue, Severity

logger = logging.getLogger(__name__)


class RuleLoadError(Exception):
    """Raised when compliance rules cannot be loaded from file."""

    pass


class BaseDetector:
    """Base detector that loads rules from JSON and performs detection.

    Implements the ComplianceDetector protocol with support for
    absence, presence, and structure rule types.

    Attributes:
        category: The category name for this detector (e.g., 'ai_disclosure').

    Example:
        >>> detector = BaseDetector(rules_path=Path("rules/ai_disclosure.json"))
        >>> issues = detector.detect("Your document text here...")
    """

    def __init__(self, rules_path: Path) -> None:
        """Initialize detector by loading rules from JSON file.

        Args:
            rules_path: Path to the JSON file containing compliance rules.

        Raises:
            RuleLoadError: If the rules file cannot be loaded or is invalid.
        """
        self._rules_data = self._load_rules(rules_path)
        self._category: str = str(self._rules_data["category"])
        self._rules: list[dict[str, Any]] = self._rules_data.get("rules", [])

    def _load_rules(self, rules_path: Path) -> dict[str, Any]:
        """Load and validate rules from JSON file.

        Args:
            rules_path: Path to the JSON rules file.

        Returns:
            Dictionary containing the parsed rules data.

        Raises:
            RuleLoadError: If file not found, invalid JSON, or missing required fields.
        """
        if not rules_path.exists():
            raise RuleLoadError(f"Rules file not found: {rules_path}")

        try:
            with open(rules_path, encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise RuleLoadError(f"Invalid JSON in rules file: {e}") from e

        # Validate required fields
        if "category" not in data:
            raise RuleLoadError("Rules file missing required 'category' field")
        if "rules" not in data:
            raise RuleLoadError("Rules file missing required 'rules' field")

        # Cast to ensure proper typing
        result: dict[str, Any] = dict(data)
        return result

    @property
    def category(self) -> str:
        """Return the detector category name.

        Returns:
            Category identifier string (e.g., 'ai_disclosure', 'gdpr').
        """
        return self._category

    def detect(self, text: str) -> list[ComplianceIssue]:
        """Analyze text and return list of compliance issues.

        Args:
            text: Document text to analyze.

        Returns:
            List of ComplianceIssue objects for any violations found.
        """
        if not text or not text.strip():
            return []

        issues: list[ComplianceIssue] = []

        for rule in self._rules:
            rule_type = rule.get("type", "presence")

            if rule_type == "absence":
                issues.extend(self._detect_absence(text, rule))
            elif rule_type == "presence":
                issues.extend(self._detect_presence(text, rule))
            elif rule_type == "structure":
                issues.extend(self._detect_structure(text, rule))
            else:
                logger.warning(f"Unknown rule type: {rule_type} in rule {rule.get('id')}")

        return issues

    def _detect_absence(
        self, text: str, rule: dict[str, Any]
    ) -> list[ComplianceIssue]:
        """Detect absence-type violations.

        Absence rules flag issues when context patterns ARE found but
        required phrases are NOT found.

        Args:
            text: Text to analyze.
            rule: The absence rule definition.

        Returns:
            List of issues (empty if no violation, one issue if violation found).
        """
        context_patterns = rule.get("context_patterns", [])
        required_phrases = rule.get("required_phrases", [])

        # Check if any context pattern is present (case-insensitive)
        text_lower = text.lower()
        context_found = any(
            pattern.lower() in text_lower for pattern in context_patterns
        )

        if not context_found:
            return []

        # Check if any required phrase is present
        required_found = any(
            phrase.lower() in text_lower for phrase in required_phrases
        )

        if required_found:
            return []

        # Context found but required phrase missing - create issue
        return [
            ComplianceIssue(
                category=self._category,
                severity=self._parse_severity(rule.get("severity", "medium")),
                issue=rule.get("name", "Compliance Issue"),
                text_match=None,
                line_number=None,
                suggestion=rule.get("suggestion", "Review and address this issue."),
            )
        ]

    def _detect_presence(
        self, text: str, rule: dict[str, Any]
    ) -> list[ComplianceIssue]:
        """Detect presence-type violations.

        Presence rules flag issues when problematic patterns ARE found.

        Args:
            text: Text to analyze.
            rule: The presence rule definition.

        Returns:
            List of issues (one for each pattern match found).
        """
        patterns = rule.get("patterns", [])
        issues: list[ComplianceIssue] = []
        text_lower = text.lower()
        lines = text.split("\n")

        for pattern in patterns:
            pattern_lower = pattern.lower()
            if pattern_lower in text_lower:
                # Find the line number where the match occurs
                line_number = self._find_line_number(lines, pattern_lower)

                # Find the actual matched text (preserving original case)
                text_match = self._find_match_text(text, pattern_lower)

                issues.append(
                    ComplianceIssue(
                        category=self._category,
                        severity=self._parse_severity(rule.get("severity", "medium")),
                        issue=rule.get("name", "Compliance Issue"),
                        text_match=text_match,
                        line_number=line_number,
                        suggestion=rule.get("suggestion", "Review and address this issue."),
                    )
                )

        return issues

    def _detect_structure(
        self, text: str, rule: dict[str, Any]
    ) -> list[ComplianceIssue]:
        """Detect structure-type violations.

        Structure rules check for required sections in documents.

        Args:
            text: Text to analyze.
            rule: The structure rule definition.

        Returns:
            List of issues (one for each missing required section).
        """
        required_sections = rule.get("required_sections", [])
        issues: list[ComplianceIssue] = []
        text_lower = text.lower()

        for section in required_sections:
            section_lower = section.lower()
            if section_lower not in text_lower:
                issues.append(
                    ComplianceIssue(
                        category=self._category,
                        severity=self._parse_severity(rule.get("severity", "medium")),
                        issue=f"Missing required section: {section}",
                        text_match=None,
                        line_number=None,
                        suggestion=rule.get("suggestion", f"Add a '{section}' section."),
                    )
                )

        return issues

    def _parse_severity(self, severity_str: str) -> Severity:
        """Parse severity string to Severity enum.

        Args:
            severity_str: Severity as lowercase string.

        Returns:
            Corresponding Severity enum value.
        """
        severity_map = {
            "critical": Severity.CRITICAL,
            "high": Severity.HIGH,
            "medium": Severity.MEDIUM,
            "low": Severity.LOW,
        }
        return severity_map.get(severity_str.lower(), Severity.MEDIUM)

    def _find_line_number(self, lines: list[str], pattern_lower: str) -> int | None:
        """Find the line number containing a pattern (1-indexed).

        Args:
            lines: List of lines from the text.
            pattern_lower: Lowercase pattern to search for.

        Returns:
            Line number (1-indexed) or None if not found.
        """
        for i, line in enumerate(lines, start=1):
            if pattern_lower in line.lower():
                return i
        return None

    def _find_match_text(self, text: str, pattern_lower: str) -> str | None:
        """Find the actual matched text preserving original case.

        Args:
            text: Original text.
            pattern_lower: Lowercase pattern.

        Returns:
            Matched text with original case, or None if not found.
        """
        # Use regex to find case-insensitive match and preserve original case
        match = re.search(re.escape(pattern_lower), text, re.IGNORECASE)
        if match:
            return match.group(0)
        return None
