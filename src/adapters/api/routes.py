"""API routes for ComplianceGuard AI.

Compliance Scanner API endpoints.
"""

import logging
from enum import Enum

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from src.adapters.api.dependencies import get_analyzer, get_file_parser
from src.adapters.api.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    HealthResponse,
    UploadResponse,
)
from src.adapters.parsers.file_parser import (
    FileParseError,
    FileParser,
    UnsupportedFormatError,
)
from src.adapters.reports.pdf_generator import generate_pdf_report
from src.core.analyzer import ComplianceAnalyzer
from src.core.models import DocumentType

logger = logging.getLogger(__name__)

router = APIRouter()


class DocumentTypeForm(str, Enum):
    """Document type enum for form data."""

    privacy_policy = "privacy_policy"
    terms_of_service = "terms_of_service"
    cookie_notice = "cookie_notice"
    email = "email"
    contract = "contract"
    other = "other"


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
    response_model=AnalyzeResponse,
    summary="Analyze document for compliance",
    description="Analyzes text for GDPR, AI Act, and privacy compliance issues.",
    tags=["Analysis"],
)
async def analyze_document(
    request: AnalyzeRequest,
    analyzer: ComplianceAnalyzer = Depends(get_analyzer),
) -> AnalyzeResponse:
    """Analyze document text for compliance issues.

    Args:
        request: Analysis request containing text and optional document type.
        analyzer: ComplianceAnalyzer instance (injected).

    Returns:
        AnalyzeResponse with score, grade, issues, and summary.
    """
    logger.info(
        "Analyzing document (length=%d, type=%s)",
        len(request.text),
        request.document_type,
    )

    result = analyzer.analyze(request.text, request.document_type)

    logger.info(
        "Analysis complete (score=%d, grade=%s, issues=%d)",
        result.score,
        result.grade,
        len(result.issues),
    )

    return AnalyzeResponse.from_analysis_result(result)


@router.post(
    "/analyze/pdf",
    summary="Analyze document and generate PDF report",
    description="Analyzes text for compliance issues and returns a PDF report.",
    tags=["Analysis"],
    response_class=StreamingResponse,
    responses={
        200: {
            "content": {"application/pdf": {}},
            "description": "PDF compliance report",
        }
    },
)
async def analyze_document_pdf(
    request: AnalyzeRequest,
    analyzer: ComplianceAnalyzer = Depends(get_analyzer),
) -> StreamingResponse:
    """Analyze document and generate PDF compliance report.

    Args:
        request: Analysis request containing text and optional document type.
        analyzer: ComplianceAnalyzer instance (injected).

    Returns:
        StreamingResponse with PDF compliance report.
    """
    logger.info(
        "Generating PDF report (length=%d, type=%s)",
        len(request.text),
        request.document_type,
    )

    result = analyzer.analyze(request.text, request.document_type)

    logger.info(
        "Analysis complete (score=%d, grade=%s), generating PDF",
        result.score,
        result.grade,
    )

    pdf_buffer = generate_pdf_report(result)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "attachment; filename=compliance_report.pdf"
        },
    )


@router.post(
    "/upload",
    response_model=UploadResponse,
    summary="Upload and analyze document file",
    description="Upload a .txt, .pdf, or .docx file for compliance analysis.",
    tags=["Upload"],
    responses={
        400: {"description": "Invalid file (unsupported format, empty, or too large)"},
        422: {"description": "Validation error"},
    },
)
async def upload_and_analyze(
    file: UploadFile = File(..., description="Document file to analyze"),
    document_type: DocumentTypeForm | None = Form(
        default=None, description="Type of document being analyzed"
    ),
    analyzer: ComplianceAnalyzer = Depends(get_analyzer),
    parser: FileParser = Depends(get_file_parser),
) -> UploadResponse:
    """Upload and analyze a document file for compliance issues.

    Args:
        file: Uploaded file (.txt, .pdf, .docx).
        document_type: Optional document type classification.
        analyzer: ComplianceAnalyzer instance (injected).
        parser: FileParser instance (injected).

    Returns:
        UploadResponse with file metadata and analysis results.

    Raises:
        HTTPException: If file is invalid (unsupported, empty, too large).
    """
    filename = file.filename or "unknown"
    logger.info("Processing uploaded file: %s", filename)

    # Check if format is supported
    extension = parser.get_extension(filename)
    if not parser.is_supported(extension):
        logger.warning("Unsupported file format: %s", extension)
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format: {extension}. "
            f"Supported formats: {', '.join(sorted(parser.supported_extensions))}",
        )

    # Read file content
    content = await file.read()

    # Check if file is empty
    if len(content) == 0:
        logger.warning("Empty file uploaded: %s", filename)
        raise HTTPException(status_code=400, detail="File is empty")

    # Check file size
    if len(content) > parser.max_file_size_bytes:
        logger.warning(
            "File too large: %s (%d bytes)", filename, len(content)
        )
        raise HTTPException(
            status_code=400,
            detail=f"File size ({len(content)} bytes) exceeds maximum allowed "
            f"({parser.max_file_size_bytes} bytes)",
        )

    # Parse file content
    try:
        parse_result = parser.parse_bytes(content, filename)
    except (FileParseError, UnsupportedFormatError) as e:
        logger.error("Failed to parse file %s: %s", filename, str(e))
        raise HTTPException(status_code=400, detail=str(e)) from e

    logger.info(
        "File parsed: %s (type=%s, chars=%d)",
        filename,
        parse_result.file_type,
        parse_result.character_count,
    )

    # Convert form document_type to model DocumentType
    doc_type: DocumentType | None = None
    if document_type is not None:
        doc_type = DocumentType(document_type.value)

    # Analyze extracted text
    analysis_result = analyzer.analyze(parse_result.text, doc_type)

    logger.info(
        "Analysis complete: score=%d, grade=%s, issues=%d",
        analysis_result.score,
        analysis_result.grade,
        len(analysis_result.issues),
    )

    return UploadResponse.from_parse_and_analysis(parse_result, analysis_result)


@router.post(
    "/upload/pdf",
    summary="Upload document and generate PDF report",
    description="Upload a .txt, .pdf, or .docx file and receive a PDF compliance report.",
    tags=["Upload"],
    response_class=StreamingResponse,
    responses={
        200: {
            "content": {"application/pdf": {}},
            "description": "PDF compliance report",
        },
        400: {"description": "Invalid file (unsupported format, empty, or too large)"},
    },
)
async def upload_and_generate_pdf(
    file: UploadFile = File(..., description="Document file to analyze"),
    document_type: DocumentTypeForm | None = Form(
        default=None, description="Type of document being analyzed"
    ),
    analyzer: ComplianceAnalyzer = Depends(get_analyzer),
    parser: FileParser = Depends(get_file_parser),
) -> StreamingResponse:
    """Upload document and generate PDF compliance report.

    Args:
        file: Uploaded file (.txt, .pdf, .docx).
        document_type: Optional document type classification.
        analyzer: ComplianceAnalyzer instance (injected).
        parser: FileParser instance (injected).

    Returns:
        StreamingResponse with PDF compliance report.

    Raises:
        HTTPException: If file is invalid (unsupported, empty, too large).
    """
    filename = file.filename or "unknown"
    logger.info("Processing uploaded file for PDF report: %s", filename)

    # Check if format is supported
    extension = parser.get_extension(filename)
    if not parser.is_supported(extension):
        logger.warning("Unsupported file format: %s", extension)
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format: {extension}. "
            f"Supported formats: {', '.join(sorted(parser.supported_extensions))}",
        )

    # Read file content
    content = await file.read()

    # Check if file is empty
    if len(content) == 0:
        logger.warning("Empty file uploaded: %s", filename)
        raise HTTPException(status_code=400, detail="File is empty")

    # Check file size
    if len(content) > parser.max_file_size_bytes:
        logger.warning(
            "File too large: %s (%d bytes)", filename, len(content)
        )
        raise HTTPException(
            status_code=400,
            detail=f"File size ({len(content)} bytes) exceeds maximum allowed "
            f"({parser.max_file_size_bytes} bytes)",
        )

    # Parse file content
    try:
        parse_result = parser.parse_bytes(content, filename)
    except (FileParseError, UnsupportedFormatError) as e:
        logger.error("Failed to parse file %s: %s", filename, str(e))
        raise HTTPException(status_code=400, detail=str(e)) from e

    logger.info(
        "File parsed for PDF: %s (type=%s, chars=%d)",
        filename,
        parse_result.file_type,
        parse_result.character_count,
    )

    # Convert form document_type to model DocumentType
    doc_type: DocumentType | None = None
    if document_type is not None:
        doc_type = DocumentType(document_type.value)

    # Analyze extracted text
    analysis_result = analyzer.analyze(parse_result.text, doc_type)

    logger.info(
        "PDF analysis complete: score=%d, grade=%s",
        analysis_result.score,
        analysis_result.grade,
    )

    # Generate PDF report
    pdf_buffer = generate_pdf_report(analysis_result)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "attachment; filename=compliance_report.pdf"
        },
    )
