"""Domain models for ComplianceGuard AI compliance detection."""

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Severity(str, Enum):
    """Severity levels for compliance issues."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class DocumentType(str, Enum):
    """Types of documents that can be analyzed."""

    PRIVACY_POLICY = "privacy_policy"
    TERMS_OF_SERVICE = "terms_of_service"
    COOKIE_NOTICE = "cookie_notice"
    EMAIL = "email"
    CONTRACT = "contract"
    OTHER = "other"


class ComplianceIssue(BaseModel):
    """Represents a single compliance issue found in text."""

    category: str
    severity: Severity
    issue: str
    text_match: str | None = None
    line_number: int | None = None
    suggestion: str


class AnalysisResult(BaseModel):
    """Complete analysis result from compliance scanning."""

    score: int = Field(ge=0, le=100)
    grade: Literal["A", "B", "C", "D", "F"]
    issues: list[ComplianceIssue]
    summary: dict[str, int]
    document_type: DocumentType | None = None
