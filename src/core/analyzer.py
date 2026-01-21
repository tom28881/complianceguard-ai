"""BiasAnalyzer orchestrator for FairHire AI.

Aggregates results from multiple bias detectors and produces
a unified AnalysisResult with overall score and summary.
"""

import hashlib
import logging
from collections.abc import Sequence
from datetime import UTC, datetime

from src.core.detectors.base import BiasDetector
from src.core.models import AnalysisResult, BiasFlag, DetectorResult
from src.core.scorer import calculate_score

logger = logging.getLogger(__name__)


class BiasAnalyzer:
    """Orchestrates bias detection across multiple detectors.

    Takes text input, runs it through all registered detectors,
    aggregates results, calculates overall score, and generates summary.
    """

    def __init__(self, detectors: Sequence[BiasDetector]) -> None:
        """Initialize BiasAnalyzer with a list of detectors.

        Args:
            detectors: Sequence of BiasDetector implementations.

        Raises:
            ValueError: If detectors list is empty.
        """
        if not detectors:
            raise ValueError("At least one detector must be provided")

        self._detectors = list(detectors)
        logger.info(
            "BiasAnalyzer initialized with %d detectors: %s",
            len(self._detectors),
            [d.detector_type for d in self._detectors],
        )

    @property
    def detectors(self) -> list[BiasDetector]:
        """Return list of registered detectors."""
        return self._detectors

    def analyze(self, text: str) -> AnalysisResult:
        """Analyze text for bias using all registered detectors.

        Args:
            text: The job description or text to analyze.

        Returns:
            AnalysisResult containing aggregated results from all detectors.
        """
        logger.debug("Starting analysis of text (%d chars)", len(text))

        # Run all detectors
        detector_results: list[DetectorResult] = []
        all_flags: list[BiasFlag] = []

        for detector in self._detectors:
            try:
                detector_result = detector.detect(text)
                detector_results.append(detector_result)
                all_flags.extend(detector_result.flags)
                logger.debug(
                    "Detector '%s' found %d flags",
                    detector.detector_type,
                    len(detector_result.flags),
                )
            except Exception as e:
                logger.error(
                    "Detector '%s' failed: %s",
                    detector.detector_type,
                    str(e),
                )
                # Add empty result for failed detector
                detector_results.append(
                    DetectorResult(
                        detector_type=detector.detector_type,
                        flags=[],
                        confidence=0.0,
                    )
                )

        # Calculate overall score
        overall_score = calculate_score(all_flags)

        # Generate summary
        summary = self._generate_summary(overall_score, all_flags)

        # Create final analysis result
        analysis_result = AnalysisResult(
            text_hash=self._hash_text(text),
            overall_score=overall_score,
            detector_results=detector_results,
            summary=summary,
            timestamp=datetime.now(UTC).isoformat(),
        )

        logger.info(
            "Analysis complete: score=%d, flags=%d",
            overall_score,
            len(all_flags),
        )

        return analysis_result

    def _hash_text(self, text: str) -> str:
        """Generate SHA256 hash of input text.

        Args:
            text: Input text to hash.

        Returns:
            Hexadecimal hash string.
        """
        return hashlib.sha256(text.encode()).hexdigest()

    def _generate_summary(self, score: int, flags: list[BiasFlag]) -> str:
        """Generate human-readable summary of analysis results.

        Args:
            score: Overall bias score (0-100).
            flags: List of all detected bias flags.

        Returns:
            Summary string describing the analysis results.
        """
        flag_count = len(flags)

        if flag_count == 0:
            return (
                "Excellent! No bias detected in this text. "
                "The language appears inclusive and neutral."
            )

        if score >= 90:
            severity_word = "minor"
        elif score >= 70:
            severity_word = "moderate"
        elif score >= 50:
            severity_word = "significant"
        else:
            severity_word = "severe"

        issue_word = "issue" if flag_count == 1 else "issues"

        return (
            f"Found {flag_count} potential bias {issue_word} with {severity_word} impact. "
            f"Score: {score}/100. Review the flagged terms and consider the suggested alternatives."
        )
