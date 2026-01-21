"""AI Disclosure Compliance Detector.

Detects compliance issues related to AI/automated decision-making disclosure
requirements under GDPR Article 22 and EU AI Act.

Rules covered:
- ai_001: Missing AI Usage Disclosure
- ai_002: No Human Review Option (CRITICAL - GDPR Art. 22)
- ai_003: No Explanation of AI Logic
- ai_004: Deceptive AI Transparency Claims
- ai_005: Hidden Automated Profiling
- ai_006: No AI Data Sources Disclosure
- ai_007: Unlimited AI Decision Scope
- ai_008: Missing AI Impact Assessment Reference
"""

from pathlib import Path

from src.core.detectors.base import BaseDetector

# Default path to AI disclosure rules relative to project root
DEFAULT_RULES_PATH = Path(__file__).parent.parent.parent.parent / "data" / "compliance_rules" / "ai_disclosure.json"


class AIDisclosureDetector(BaseDetector):
    """Detector for AI/automated decision-making disclosure compliance.

    Inherits from BaseDetector and uses the ai_disclosure.json rules file
    to detect missing disclosures, deceptive claims, and GDPR Article 22
    violations related to automated decision-making.

    Attributes:
        category: Always 'ai_disclosure' when using default rules.

    Example:
        >>> detector = AIDisclosureDetector()
        >>> issues = detector.detect("Our AI makes automated decisions.")
        >>> for issue in issues:
        ...     print(f"{issue.severity}: {issue.issue}")
    """

    def __init__(self, rules_path: Path | None = None) -> None:
        """Initialize AIDisclosureDetector with rules.

        Args:
            rules_path: Optional path to custom rules JSON file.
                        If not provided, uses the default ai_disclosure.json.

        Raises:
            RuleLoadError: If the rules file cannot be loaded or is invalid.
        """
        path = rules_path if rules_path is not None else DEFAULT_RULES_PATH
        super().__init__(rules_path=path)
