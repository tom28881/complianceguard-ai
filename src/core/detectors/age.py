"""Age bias detector implementation."""

import json
import logging
import re
from pathlib import Path
from typing import Any

from src.core.detectors.base import BaseBiasDetector
from src.core.models import BiasFlag, BiasSeverity, BiasType, DetectorResult

logger = logging.getLogger(__name__)


class AgeBiasDetector(BaseBiasDetector):
    """Detects age bias in job descriptions using word lists and patterns."""

    WORDLIST_PATH = Path("data/wordlists/age_coded.json")

    def __init__(self, wordlist_path: Path | None = None) -> None:
        """
        Initialize the detector with word lists.

        Args:
            wordlist_path: Optional custom path to word list JSON.
        """
        self._wordlist_path = wordlist_path or self.WORDLIST_PATH
        self._wordlist: dict[str, Any] = self._load_wordlist()

    @property
    def detector_type(self) -> str:
        """Return detector type identifier."""
        return "age"

    def _load_wordlist(self) -> dict[str, Any]:
        """Load word list from JSON file."""
        try:
            with open(self._wordlist_path, encoding="utf-8") as f:
                data: dict[str, Any] = json.load(f)
                return data
        except FileNotFoundError:
            logger.warning(f"Word list not found at {self._wordlist_path}, using defaults")
            return self._get_default_wordlist()
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in word list: {e}")
            return self._get_default_wordlist()

    def _get_default_wordlist(self) -> dict[str, Any]:
        """Return minimal default word list for fallback."""
        return {
            "youth_coded": {
                "high_severity": [
                    {
                        "term": "digital native",
                        "explanation": "Age-biased term",
                        "suggestion": "tech-savvy",
                    }
                ],
                "medium_severity": [],
                "low_severity": [],
            },
            "experience_caps": [],
            "age_proxies": [],
        }

    def detect(self, text: str) -> DetectorResult:
        """
        Analyze text for age bias.

        Args:
            text: The job description text to analyze.

        Returns:
            DetectorResult with detected bias flags.
        """
        text = self._normalize_text(text)
        if not text:
            return DetectorResult(detector_type=self.detector_type, flags=[], confidence=1.0)

        flags: list[BiasFlag] = []

        # Detect youth-coded words
        flags.extend(self._detect_youth_coded(text))

        # Detect experience caps (ADEA violation risk)
        flags.extend(self._detect_experience_caps(text))

        # Detect age proxy terms
        flags.extend(self._detect_age_proxies(text))

        # Calculate confidence based on text length
        confidence = self._calculate_confidence(text, len(flags))

        return DetectorResult(
            detector_type=self.detector_type,
            flags=flags,
            confidence=confidence,
        )

    def _detect_youth_coded(self, text: str) -> list[BiasFlag]:
        """Detect youth-coded words in text."""
        flags: list[BiasFlag] = []
        text_lower = text.lower()

        youth_words = self._wordlist.get("youth_coded", {})

        severity_map = {
            "high_severity": BiasSeverity.HIGH,
            "medium_severity": BiasSeverity.MEDIUM,
            "low_severity": BiasSeverity.LOW,
        }

        for severity_key, severity_enum in severity_map.items():
            words = youth_words.get(severity_key, [])
            for word_entry in words:
                term = word_entry["term"].lower()
                pattern = rf"\b{re.escape(term)}\b"

                for match in re.finditer(pattern, text_lower):
                    start, end = match.start(), match.end()
                    original_phrase = text[start:end]

                    flags.append(
                        BiasFlag(
                            bias_type=BiasType.AGE,
                            severity=severity_enum,
                            phrase=original_phrase,
                            position=(start, end),
                            explanation=word_entry.get(
                                "explanation", "Youth-coded term"
                            ),
                            suggestion=word_entry.get("suggestion"),
                        )
                    )

        return flags

    def _detect_experience_caps(self, text: str) -> list[BiasFlag]:
        """
        Detect experience caps that may discriminate against older workers.

        Patterns like 'no more than X years' or '3-5 years experience' can
        be used to exclude older, more experienced candidates (ADEA risk).
        """
        flags: list[BiasFlag] = []
        text_lower = text.lower()

        for cap_entry in self._wordlist.get("experience_caps", []):
            pattern = cap_entry["pattern"]
            severity_str = cap_entry.get("severity", "high")
            severity = self._parse_severity(severity_str)

            try:
                for match in re.finditer(pattern, text_lower, re.IGNORECASE):
                    start, end = match.start(), match.end()
                    original_phrase = text[start:end]

                    flags.append(
                        BiasFlag(
                            bias_type=BiasType.AGE,
                            severity=severity,
                            phrase=original_phrase,
                            position=(start, end),
                            explanation=cap_entry.get(
                                "explanation", "Experience cap may exclude older workers"
                            ),
                            suggestion=cap_entry.get("suggestion"),
                        )
                    )
            except re.error as e:
                logger.error(f"Invalid regex pattern in experience_caps: {pattern}, error: {e}")

        return flags

    def _detect_age_proxies(self, text: str) -> list[BiasFlag]:
        """Detect proxy terms that are often used to discriminate by age."""
        flags: list[BiasFlag] = []
        text_lower = text.lower()

        for proxy_entry in self._wordlist.get("age_proxies", []):
            term = proxy_entry["term"].lower()
            pattern = rf"\b{re.escape(term)}\b"
            severity_str = proxy_entry.get("severity", "medium")
            severity = self._parse_severity(severity_str)

            for match in re.finditer(pattern, text_lower):
                start, end = match.start(), match.end()
                original_phrase = text[start:end]

                flags.append(
                    BiasFlag(
                        bias_type=BiasType.AGE,
                        severity=severity,
                        phrase=original_phrase,
                        position=(start, end),
                        explanation=proxy_entry.get(
                            "explanation", "Age proxy term"
                        ),
                        suggestion=proxy_entry.get("suggestion"),
                    )
                )

        return flags

    def _parse_severity(self, severity_str: str) -> BiasSeverity:
        """Parse severity string to enum."""
        severity_map = {
            "high": BiasSeverity.HIGH,
            "medium": BiasSeverity.MEDIUM,
            "low": BiasSeverity.LOW,
        }
        return severity_map.get(severity_str.lower(), BiasSeverity.MEDIUM)

    def _calculate_confidence(self, text: str, flag_count: int) -> float:
        """
        Calculate confidence score for the detection.

        Higher confidence for longer texts with clear patterns.
        """
        confidence = 0.85

        text_length = len(text)
        if text_length > 500:
            confidence += 0.1
        elif text_length < 50:
            confidence -= 0.1

        return max(0.0, min(1.0, confidence))
