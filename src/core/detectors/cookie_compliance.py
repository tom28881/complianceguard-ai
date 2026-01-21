"""Cookie Compliance Detector.

Detects compliance issues related to EU ePrivacy Directive (Cookie Law)
requirements for cookie consent and disclosure.

Rules covered:
- cc_001: No Prior Consent Mechanism (CRITICAL)
- cc_002: No Cookie Reject Option (CRITICAL)
- cc_003: No Granular Cookie Control
- cc_004: No Cookie Duration Disclosure
- cc_005: No Third-Party Cookie Disclosure
- cc_006: No Consent Withdrawal Mechanism (CRITICAL)
- cc_007: Implied Consent From Browsing (CRITICAL) - presence rule
- cc_008: Dark Pattern Cookie Banner - presence rule
"""

from pathlib import Path

from src.core.detectors.base import BaseDetector

# Default path to cookie compliance rules relative to project root
DEFAULT_RULES_PATH = Path(__file__).parent.parent.parent.parent / "data" / "compliance_rules" / "cookie_compliance.json"


class CookieComplianceDetector(BaseDetector):
    """Detector for EU ePrivacy Directive cookie compliance.

    Inherits from BaseDetector and uses the cookie_compliance.json rules file
    to detect missing required elements in cookie policies and banners as
    mandated by the ePrivacy Directive and EDPB guidelines.

    Attributes:
        category: Always 'cookie_compliance' when using default rules.

    Example:
        >>> detector = CookieComplianceDetector()
        >>> issues = detector.detect("We use cookies on this website.")
        >>> for issue in issues:
        ...     print(f"{issue.severity}: {issue.issue}")
    """

    def __init__(self, rules_path: Path | None = None) -> None:
        """Initialize CookieComplianceDetector with rules.

        Args:
            rules_path: Optional path to custom rules JSON file.
                        If not provided, uses the default cookie_compliance.json.

        Raises:
            RuleLoadError: If the rules file cannot be loaded or is invalid.
        """
        path = rules_path if rules_path is not None else DEFAULT_RULES_PATH
        super().__init__(rules_path=path)
