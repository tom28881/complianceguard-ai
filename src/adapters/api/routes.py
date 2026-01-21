"""API routes for FairHire AI."""

import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from src.adapters.api.dependencies import get_analyzer
from src.adapters.api.schemas import AnalyzeRequest, HealthResponse
from src.adapters.reports.pdf_generator import PDFReportGenerator
from src.core.models import AnalysisResult

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Returns the health status and version of the API.",
    tags=["System"],
)
async def health_check() -> HealthResponse:
    """Check API health status.

    Returns:
        HealthResponse with status and version.
    """
    return HealthResponse(status="healthy", version="1.0.0")


@router.post(
    "/analyze",
    response_model=AnalysisResult,
    summary="Analyze text for bias",
    description=(
        "Analyzes job description text for gender, age, and ability bias. "
        "Returns detailed flags with suggestions for improvement."
    ),
    tags=["Analysis"],
    responses={
        200: {"description": "Analysis completed successfully"},
        422: {"description": "Validation error - invalid or missing text"},
    },
)
async def analyze_text(request: AnalyzeRequest) -> AnalysisResult:
    """Analyze job description for bias.

    Args:
        request: AnalyzeRequest containing text to analyze.

    Returns:
        AnalysisResult with bias flags and overall score.

    Raises:
        HTTPException: If analysis fails.
    """
    try:
        analyzer = get_analyzer()
        result = analyzer.analyze(request.text)
        logger.info(
            "Analysis completed: score=%d, flags=%d",
            result.overall_score,
            sum(len(dr.flags) for dr in result.detector_results),
        )
        return result
    except Exception as e:
        logger.error("Analysis failed: %s", str(e))
        raise HTTPException(status_code=500, detail="Analysis failed") from e


@router.post(
    "/analyze/pdf",
    summary="Analyze text and return PDF report",
    description=(
        "Analyzes job description text for bias and returns a professional "
        "PDF report with detailed findings and recommendations."
    ),
    tags=["Analysis"],
    responses={
        200: {
            "description": "PDF report generated successfully",
            "content": {"application/pdf": {}},
        },
        422: {"description": "Validation error - invalid or missing text"},
    },
)
async def analyze_text_pdf(request: AnalyzeRequest) -> Response:
    """Analyze job description for bias and return PDF report.

    Args:
        request: AnalyzeRequest containing text to analyze.

    Returns:
        PDF file as downloadable response.

    Raises:
        HTTPException: If analysis or PDF generation fails.
    """
    try:
        analyzer = get_analyzer()
        result = analyzer.analyze(request.text)
        logger.info(
            "Analysis completed for PDF: score=%d, flags=%d",
            result.overall_score,
            sum(len(dr.flags) for dr in result.detector_results),
        )

        pdf_generator = PDFReportGenerator()
        pdf_bytes = pdf_generator.generate(result)

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=fairhire_report.pdf",
            },
        )
    except Exception as e:
        logger.error("PDF generation failed: %s", str(e))
        raise HTTPException(status_code=500, detail="PDF generation failed") from e
