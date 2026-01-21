"""API request and response schemas for FairHire AI."""

from pydantic import BaseModel, Field

from src.config import get_settings


class AnalyzeRequest(BaseModel):
    """Request body for POST /analyze endpoint."""

    text: str = Field(
        ...,
        min_length=1,
        max_length=get_settings().max_text_length,
        description="Job description text to analyze for bias",
        examples=["We are looking for a rockstar developer to join our team."],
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
