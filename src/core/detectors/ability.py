"""Ability bias detector implementation."""

import json
import logging
import re
from pathlib import Path
from typing import Any

from src.core.detectors.base import BaseBiasDetector
from src.core.models import BiasFlag, BiasSeverity, BiasType, DetectorResult

logger = logging.getLogger(__name__)


class AbilityBiasDetector(BaseBiasDetector):
    """Detects ableist language in job descriptions using word lists and patterns."""

    WORDLIST_PATH = Path("data/wordlists/ability_coded.json")

    # Phrases that indicate inclusive language (should not be flagged)
    INCLUSIVE_PHRASES = [
        "with or without reasonable accommodation",
        "with or without accommodation",
        "accommodations available",
        "corrected vision",
        "corrected acceptable",
    ]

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
        return "ability"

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
            "physical_requirements": {
                "high_severity": [
                    {
                        "term": "able-bodied",
                        "explanation": "Directly ableist term",
                        "suggestion": None,
                    }
                ],
                "medium_severity": [],
                "low_severity": [],
            },
            "sensory_requirements": {"high_severity": [], "medium_severity": []},
            "mental_health_stigma": {"high_severity": [], "medium_severity": [], "low_severity": []},
            "cognitive_neurodivergent": {"high_severity": [], "medium_severity": [], "low_severity": []},
            "ableist_idioms": {"high_severity": [], "medium_severity": []},
            "proxy_terms": [],
            "physical_patterns": [],
        }

    def detect(self, text: str) -> DetectorResult:
        """
        Analyze text for ability bias (ableist language).

        Args:
            text: The job description text to analyze.

        Returns:
            DetectorResult with detected bias flags.
        """
        text = self._normalize_text(text)
        if not text:
            return DetectorResult(detector_type=self.detector_type, flags=[], confidence=1.0)

        # Check if text contains inclusive language
        if self._contains_inclusive_language(text):
            return DetectorResult(detector_type=self.detector_type, flags=[], confidence=0.95)

        flags: list[BiasFlag] = []

        # Detect physical requirement terms
        flags.extend(self._detect_category_terms(text, "physical_requirements"))

        # Detect sensory requirement terms
        flags.extend(self._detect_category_terms(text, "sensory_requirements"))

        # Detect mental health stigma
        flags.extend(self._detect_category_terms(text, "mental_health_stigma"))

        # Detect cognitive/neurodivergent bias
        flags.extend(self._detect_category_terms(text, "cognitive_neurodivergent"))

        # Detect ableist idioms
        flags.extend(self._detect_category_terms(text, "ableist_idioms"))

        # Detect proxy terms
        flags.extend(self._detect_proxy_terms(text))

        # Detect physical patterns (regex)
        flags.extend(self._detect_physical_patterns(text))

        # Calculate confidence based on text length
        confidence = self._calculate_confidence(text, len(flags))

        return DetectorResult(
            detector_type=self.detector_type,
            flags=flags,
            confidence=confidence,
        )

    def _contains_inclusive_language(self, text: str) -> bool:
        """Check if text contains inclusive language indicating accommodations."""
        text_lower = text.lower()
        return any(phrase in text_lower for phrase in self.INCLUSIVE_PHRASES)

    def _detect_category_terms(self, text: str, category: str) -> list[BiasFlag]:
        """Detect terms from a specific category with severity levels."""
        flags: list[BiasFlag] = []
        text_lower = text.lower()

        category_data = self._wordlist.get(category, {})

        severity_map = {
            "high_severity": BiasSeverity.HIGH,
            "medium_severity": BiasSeverity.MEDIUM,
            "low_severity": BiasSeverity.LOW,
        }

        for severity_key, severity_enum in severity_map.items():
            terms = category_data.get(severity_key, [])
            for term_entry in terms:
                term = term_entry["term"].lower()
                pattern = rf"\b{re.escape(term)}\b"

                for match in re.finditer(pattern, text_lower):
                    start, end = match.start(), match.end()
                    original_phrase = text[start:end]

                    flags.append(
                        BiasFlag(
                            bias_type=BiasType.ABILITY,
                            severity=severity_enum,
                            phrase=original_phrase,
                            position=(start, end),
                            explanation=term_entry.get(
                                "explanation", "Potentially ableist language"
                            ),
                            suggestion=term_entry.get("suggestion"),
                        )
                    )

        return flags

    def _detect_proxy_terms(self, text: str) -> list[BiasFlag]:
        """Detect proxy terms that may indicate ableist bias."""
        flags: list[BiasFlag] = []
        text_lower = text.lower()

        for proxy_entry in self._wordlist.get("proxy_terms", []):
            term = proxy_entry["term"].lower()
            pattern = rf"\b{re.escape(term)}\b"
            severity_str = proxy_entry.get("severity", "low")
            severity = self._parse_severity(severity_str)

            for match in re.finditer(pattern, text_lower):
                start, end = match.start(), match.end()
                original_phrase = text[start:end]

                flags.append(
                    BiasFlag(
                        bias_type=BiasType.ABILITY,
                        severity=severity,
                        phrase=original_phrase,
                        position=(start, end),
                        explanation=proxy_entry.get(
                            "explanation", "Ability proxy term"
                        ),
                        suggestion=proxy_entry.get("suggestion"),
                    )
                )

        return flags

    def _detect_physical_patterns(self, text: str) -> list[BiasFlag]:
        """
        Detect physical requirement patterns using regex.

        Patterns like 'must be able to lift 50 lbs' or 'stand for 8 hours'.
        """
        flags: list[BiasFlag] = []
        text_lower = text.lower()

        for pattern_entry in self._wordlist.get("physical_patterns", []):
            pattern = pattern_entry["pattern"]
            severity_str = pattern_entry.get("severity", "medium")
            severity = self._parse_severity(severity_str)

            try:
                for match in re.finditer(pattern, text_lower, re.IGNORECASE):
                    start, end = match.start(), match.end()
                    original_phrase = text[start:end]

                    flags.append(
                        BiasFlag(
                            bias_type=BiasType.ABILITY,
                            severity=severity,
                            phrase=original_phrase,
                            position=(start, end),
                            explanation=pattern_entry.get(
                                "explanation", "Physical requirement may exclude candidates with disabilities"
                            ),
                            suggestion=pattern_entry.get("suggestion"),
                        )
                    )
            except re.error as e:
                logger.error(f"Invalid regex pattern in physical_patterns: {pattern}, error: {e}")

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
