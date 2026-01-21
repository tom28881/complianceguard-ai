"""GDPR Compliance Detector.

Detects general GDPR compliance issues related to lawful basis, data processing
agreements, records of processing, data minimization, DSAR processes, DPIA,
breach notification, and sub-processor management.

Rules covered:
- gdpr_001: No Lawful Basis Documented (CRITICAL) - Article 6
- gdpr_002: No Data Processing Agreement (HIGH) - Article 28
- gdpr_003: No Records of Processing Activities (HIGH) - Article 30
- gdpr_004: Data Minimization Violation (HIGH) - Article 5(1)(c) - presence rule
- gdpr_005: No DSAR Process (CRITICAL) - Articles 12, 15-22
- gdpr_006: No DPIA Process (HIGH) - Article 35
- gdpr_007: No Breach Notification Process (HIGH) - Articles 33/34
- gdpr_008: No Sub-processor Management (MEDIUM) - Article 28
"""

from pathlib import Path

from src.core.detectors.base import BaseDetector

# Default path to GDPR rules relative to project root
DEFAULT_RULES_PATH = Path(__file__).parent.parent.parent.parent / "data" / "compliance_rules" / "gdpr.json"


class GDPRComplianceDetector(BaseDetector):
    """Detector for general GDPR compliance requirements.

    Inherits from BaseDetector and uses the gdpr.json rules file
    to detect missing required elements in privacy policies, contracts,
    and other business documents as mandated by GDPR.

    Attributes:
        category: Always 'gdpr' when using default rules.

    Example:
        >>> detector = GDPRComplianceDetector()
        >>> issues = detector.detect("We process personal data for our business.")
        >>> for issue in issues:
        ...     print(f"{issue.severity}: {issue.issue}")
    """

    def __init__(self, rules_path: Path | None = None) -> None:
        """Initialize GDPRComplianceDetector with rules.

        Args:
            rules_path: Optional path to custom rules JSON file.
                        If not provided, uses the default gdpr.json.

        Raises:
            RuleLoadError: If the rules file cannot be loaded or is invalid.
        """
        path = rules_path if rules_path is not None else DEFAULT_RULES_PATH
        super().__init__(rules_path=path)
