"""Domain models for FairHire AI bias detection."""

from enum import Enum

from pydantic import BaseModel, Field


class BiasType(str, Enum):
    """Types of bias that can be detected."""

    GENDER = "gender"
    AGE = "age"
    ABILITY = "ability"


class BiasSeverity(str, Enum):
    """Severity levels for detected bias."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class BiasFlag(BaseModel):
    """A single instance of detected bias in text."""

    bias_type: BiasType
    severity: BiasSeverity
    phrase: str
    position: tuple[int, int]
    explanation: str
    suggestion: str | None = None


class DetectorResult(BaseModel):
    """Result from a single bias detector."""

    detector_type: str
    flags: list[BiasFlag]
    confidence: float = Field(ge=0.0, le=1.0)


class AnalysisResult(BaseModel):
    """Complete analysis result from all detectors."""

    text_hash: str
    overall_score: int = Field(ge=0, le=100)
    detector_results: list[DetectorResult]
    summary: str
    timestamp: str
