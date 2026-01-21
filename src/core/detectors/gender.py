"""Gender bias detector implementation."""

import json
import logging
import re
from pathlib import Path
from typing import Any

from src.core.detectors.base import BaseBiasDetector
from src.core.models import BiasFlag, BiasSeverity, BiasType, DetectorResult

logger = logging.getLogger(__name__)


class GenderBiasDetector(BaseBiasDetector):
    """Detects gender bias in job descriptions using word lists and patterns."""

    WORDLIST_PATH = Path("data/wordlists/gender_coded.json")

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
        return "gender"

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
            "masculine_coded": {
                "high_severity": [
                    {"term": "rockstar", "explanation": "Masculine-coded", "suggestion": "skilled"}
                ],
                "medium_severity": [],
                "low_severity": [],
            },
            "gendered_pronouns": [],
            "gendered_titles": [],
        }

    def detect(self, text: str) -> DetectorResult:
        """
        Analyze text for gender bias.

        Args:
            text: The job description text to analyze.

        Returns:
            DetectorResult with detected bias flags.
        """
        text = self._normalize_text(text)
        if not text:
            return DetectorResult(detector_type=self.detector_type, flags=[], confidence=1.0)

        flags: list[BiasFlag] = []

        # Detect masculine-coded words
        flags.extend(self._detect_masculine_coded(text))

        # Detect gendered pronouns
        flags.extend(self._detect_gendered_pronouns(text))

        # Detect gendered titles
        flags.extend(self._detect_gendered_titles(text))

        # Calculate confidence based on text length and clarity
        confidence = self._calculate_confidence(text, len(flags))

        return DetectorResult(
            detector_type=self.detector_type,
            flags=flags,
            confidence=confidence,
        )

    def _detect_masculine_coded(self, text: str) -> list[BiasFlag]:
        """Detect masculine-coded words in text."""
        flags: list[BiasFlag] = []
        text_lower = text.lower()

        masculine_words = self._wordlist.get("masculine_coded", {})

        severity_map = {
            "high_severity": BiasSeverity.HIGH,
            "medium_severity": BiasSeverity.MEDIUM,
            "low_severity": BiasSeverity.LOW,
        }

        for severity_key, severity_enum in severity_map.items():
            words = masculine_words.get(severity_key, [])
            for word_entry in words:
                term = word_entry["term"].lower()
                pattern = rf"\b{re.escape(term)}\b"

                for match in re.finditer(pattern, text_lower):
                    # Get original case from text
                    start, end = match.start(), match.end()
                    original_phrase = text[start:end]

                    flags.append(
                        BiasFlag(
                            bias_type=BiasType.GENDER,
                            severity=severity_enum,
                            phrase=original_phrase,
                            position=(start, end),
                            explanation=word_entry.get(
                                "explanation", "Masculine-coded term"
                            ),
                            suggestion=word_entry.get("suggestion"),
                        )
                    )

        return flags

    def _detect_gendered_pronouns(self, text: str) -> list[BiasFlag]:
        """Detect gendered pronouns assuming male candidates."""
        flags: list[BiasFlag] = []
        text_lower = text.lower()

        for pronoun_entry in self._wordlist.get("gendered_pronouns", []):
            pattern = pronoun_entry["pattern"]
            severity_str = pronoun_entry.get("severity", "medium")
            severity = self._parse_severity(severity_str)

            for match in re.finditer(pattern, text_lower):
                start, end = match.start(), match.end()
                original_phrase = text[start:end]

                flags.append(
                    BiasFlag(
                        bias_type=BiasType.GENDER,
                        severity=severity,
                        phrase=original_phrase,
                        position=(start, end),
                        explanation=pronoun_entry.get(
                            "explanation", "Gendered pronoun"
                        ),
                        suggestion=pronoun_entry.get("suggestion"),
                    )
                )

        return flags

    def _detect_gendered_titles(self, text: str) -> list[BiasFlag]:
        """Detect gendered job titles."""
        flags: list[BiasFlag] = []
        text_lower = text.lower()

        for title_entry in self._wordlist.get("gendered_titles", []):
            term = title_entry["term"].lower()
            pattern = rf"\b{re.escape(term)}\b"
            severity_str = title_entry.get("severity", "high")
            severity = self._parse_severity(severity_str)

            for match in re.finditer(pattern, text_lower):
                start, end = match.start(), match.end()
                original_phrase = text[start:end]

                flags.append(
                    BiasFlag(
                        bias_type=BiasType.GENDER,
                        severity=severity,
                        phrase=original_phrase,
                        position=(start, end),
                        explanation=title_entry.get(
                            "explanation", "Gendered job title"
                        ),
                        suggestion=title_entry.get("suggestion"),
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
        # Base confidence
        confidence = 0.85

        # Adjust based on text length (longer = more confident)
        text_length = len(text)
        if text_length > 500:
            confidence += 0.1
        elif text_length < 50:
            confidence -= 0.1

        # Cap at valid range
        return max(0.0, min(1.0, confidence))
