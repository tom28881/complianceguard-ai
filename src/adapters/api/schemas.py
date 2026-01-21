"""API request and response schemas for ComplianceGuard AI."""

from pydantic import BaseModel, Field

from src.config import get_settings
from src.core.models import AnalysisResult, DocumentType, Severity


class AnalyzeRequest(BaseModel):
    """Request body for POST /analyze endpoint."""

    text: str = Field(
        ...,
        min_length=1,
        max_length=get_settings().max_text_length,
        description="Document text to analyze for compliance issues",
        examples=["Our privacy policy describes how we collect and use your data."],
    )
    document_type: DocumentType | None = Field(
        default=None,
        description="Type of document being analyzed (optional)",
        examples=["privacy_policy", "cookie_notice"],
    )


class IssueResponse(BaseModel):
    """Single compliance issue in response."""

    category: str = Field(description="Compliance category (e.g., ai_disclosure, gdpr)")
    severity: Severity = Field(description="Issue severity level")
    issue: str = Field(description="Description of the compliance issue")
    text_match: str | None = Field(
        default=None, description="Text snippet that triggered the issue"
    )
    line_number: int | None = Field(
        default=None, description="Line number where issue was found"
    )
    suggestion: str = Field(description="Recommended fix for the issue")


class AnalyzeResponse(BaseModel):
    """Response body for POST /analyze endpoint."""

    score: int = Field(ge=0, le=100, description="Compliance score (0-100, higher is better)")
    grade: str = Field(description="Letter grade (A-F)")
    issues: list[IssueResponse] = Field(description="List of compliance issues found")
    summary: dict[str, int] = Field(
        description="Issue count by severity (critical, high, medium, low)"
    )
    document_type: DocumentType | None = Field(
        default=None, description="Document type if provided"
    )

    @classmethod
    def from_analysis_result(cls, result: AnalysisResult) -> "AnalyzeResponse":
        """Convert AnalysisResult to API response.

        Args:
            result: Analysis result from ComplianceAnalyzer.

        Returns:
            AnalyzeResponse instance.
        """
        return cls(
            score=result.score,
            grade=result.grade,
            issues=[
                IssueResponse(
                    category=issue.category,
                    severity=issue.severity,
                    issue=issue.issue,
                    text_match=issue.text_match,
                    line_number=issue.line_number,
                    suggestion=issue.suggestion,
                )
                for issue in result.issues
            ],
            summary=result.summary,
            document_type=result.document_type,
        )


class HealthResponse(BaseModel):
    """Response body for GET /health endpoint."""

    status: str = Field(
        default="healthy",
        description="Current health status of the API",
    )
    version: str = Field(
        default="1.0.0",
        description="API version",
    )


class ErrorResponse(BaseModel):
    """Standard error response format."""

    detail: str = Field(description="Error description")
    code: str | None = Field(default=None, description="Error code for programmatic handling")


class UploadResponse(BaseModel):
    """Response body for POST /upload endpoint."""

    # File metadata
    filename: str = Field(description="Original filename")
    file_type: str = Field(description="File extension (e.g., .txt, .pdf)")
    page_count: int = Field(ge=1, description="Number of pages in document")
    character_count: int = Field(ge=0, description="Character count of extracted text")

    # Analysis results
    score: int = Field(ge=0, le=100, description="Compliance score (0-100, higher is better)")
    grade: str = Field(description="Letter grade (A-F)")
    issues: list[IssueResponse] = Field(description="List of compliance issues found")
    summary: dict[str, int] = Field(
        description="Issue count by severity (critical, high, medium, low)"
    )
    document_type: DocumentType | None = Field(
        default=None, description="Document type if provided"
    )

    @classmethod
    def from_parse_and_analysis(
        cls,
        parse_result: "ParseResult",
        analysis_result: AnalysisResult,
    ) -> "UploadResponse":
        """Create response from parse and analysis results.

        Args:
            parse_result: File parsing result with metadata.
            analysis_result: Compliance analysis result.

        Returns:
            UploadResponse instance.
        """
        return cls(
            filename=parse_result.filename,
            file_type=parse_result.file_type,
            page_count=parse_result.page_count,
            character_count=parse_result.character_count,
            score=analysis_result.score,
            grade=analysis_result.grade,
            issues=[
                IssueResponse(
                    category=issue.category,
                    severity=issue.severity,
                    issue=issue.issue,
                    text_match=issue.text_match,
                    line_number=issue.line_number,
                    suggestion=issue.suggestion,
                )
                for issue in analysis_result.issues
            ],
            summary=analysis_result.summary,
            document_type=analysis_result.document_type,
        )


# Import ParseResult for type hints (avoid circular imports)
from src.adapters.parsers.file_parser import ParseResult  # noqa: E402
