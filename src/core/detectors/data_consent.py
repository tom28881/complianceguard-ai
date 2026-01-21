"""Data Consent Compliance Detector.

Detects compliance issues related to data consent requirements
under GDPR Articles 6, 7, and 13.

Rules covered:
- dc_001: Missing Explicit Consent Language (HIGH)
- dc_002: Pre-ticked or Opt-out Only Consent (CRITICAL)
- dc_003: No Withdrawal Rights Information (CRITICAL)
- dc_004: Bundled Consent Without Granularity (HIGH)
- dc_005: No Processing Purposes Disclosed (HIGH)
- dc_006: No Legitimate Interest Documentation (MEDIUM)
- dc_007: Vague or Unlimited Processing Purposes (HIGH)
- dc_008: No Data Controller Identification (MEDIUM)
"""

from pathlib import Path

from src.core.detectors.base import BaseDetector

# Default path to data consent rules relative to project root
DEFAULT_RULES_PATH = (
    Path(__file__).parent.parent.parent.parent
    / "data"
    / "compliance_rules"
    / "data_consent.json"
)


class DataConsentDetector(BaseDetector):
    """Detector for data consent compliance under GDPR.

    Inherits from BaseDetector and uses the data_consent.json rules file
    to detect missing consent language, pre-ticked boxes, bundled consent,
    and other GDPR consent violations.

    Attributes:
        category: Always 'data_consent' when using default rules.

    Example:
        >>> detector = DataConsentDetector()
        >>> issues = detector.detect("By using this site, you consent to all.")
        >>> for issue in issues:
        ...     print(f"{issue.severity}: {issue.issue}")
    """

    def __init__(self, rules_path: Path | None = None) -> None:
        """Initialize DataConsentDetector with rules.

        Args:
            rules_path: Optional path to custom rules JSON file.
                        If not provided, uses the default data_consent.json.

        Raises:
            RuleLoadError: If the rules file cannot be loaded or is invalid.
        """
        path = rules_path if rules_path is not None else DEFAULT_RULES_PATH
        super().__init__(rules_path=path)
