"""Privacy Policy Compliance Detector.

Detects compliance issues related to GDPR privacy policy requirements
under Articles 13 and 14.

Rules covered:
- pp_001: No Data Retention Period Specified
- pp_002: No Third Party Disclosure Information
- pp_003: No International Transfer Information (CRITICAL)
- pp_004: Missing Data Subject Rights Information (CRITICAL)
- pp_005: No Supervisory Authority Contact Information
- pp_006: No Legal Basis Specified for Processing
- pp_007: No DPO Contact Information
- pp_008: Unlimited Data Retention Claims
"""

from pathlib import Path

from src.core.detectors.base import BaseDetector

# Default path to privacy policy rules relative to project root
DEFAULT_RULES_PATH = Path(__file__).parent.parent.parent.parent / "data" / "compliance_rules" / "privacy_policy.json"


class PrivacyPolicyDetector(BaseDetector):
    """Detector for privacy policy GDPR compliance.

    Inherits from BaseDetector and uses the privacy_policy.json rules file
    to detect missing required elements in privacy policies as mandated
    by GDPR Articles 13 and 14.

    Attributes:
        category: Always 'privacy_policy' when using default rules.

    Example:
        >>> detector = PrivacyPolicyDetector()
        >>> issues = detector.detect("We collect your personal data.")
        >>> for issue in issues:
        ...     print(f"{issue.severity}: {issue.issue}")
    """

    def __init__(self, rules_path: Path | None = None) -> None:
        """Initialize PrivacyPolicyDetector with rules.

        Args:
            rules_path: Optional path to custom rules JSON file.
                        If not provided, uses the default privacy_policy.json.

        Raises:
            RuleLoadError: If the rules file cannot be loaded or is invalid.
        """
        path = rules_path if rules_path is not None else DEFAULT_RULES_PATH
        super().__init__(rules_path=path)
