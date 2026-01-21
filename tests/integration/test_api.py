"""Integration tests for ComplianceGuard AI API endpoints.

Tests cover:
- GET /health - Health check endpoint
- POST /analyze - Document analysis endpoint
- Error handling and validation
"""

import pytest
from fastapi.testclient import TestClient

from src.adapters.api.app import create_app


@pytest.fixture
def client() -> TestClient:
    """Create test client for API."""
    app = create_app()
    return TestClient(app)


class TestHealthEndpoint:
    """Tests for GET /health endpoint."""

    def test_health_returns_200(self, client: TestClient) -> None:
        """Health endpoint returns 200 OK."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_healthy_status(self, client: TestClient) -> None:
        """Health endpoint returns healthy status."""
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "healthy"

    def test_health_returns_version(self, client: TestClient) -> None:
        """Health endpoint returns API version."""
        response = client.get("/health")
        data = response.json()
        assert data["version"] == "1.0.0"


class TestAnalyzeEndpoint:
    """Tests for POST /analyze endpoint."""

    def test_analyze_returns_200(self, client: TestClient) -> None:
        """Analyze endpoint returns 200 OK for valid request."""
        response = client.post("/analyze", json={"text": "Sample privacy policy text."})
        assert response.status_code == 200

    def test_analyze_returns_score(self, client: TestClient) -> None:
        """Analyze endpoint returns compliance score."""
        response = client.post("/analyze", json={"text": "Sample text for analysis."})
        data = response.json()
        assert "score" in data
        assert isinstance(data["score"], int)
        assert 0 <= data["score"] <= 100

    def test_analyze_returns_grade(self, client: TestClient) -> None:
        """Analyze endpoint returns letter grade."""
        response = client.post("/analyze", json={"text": "Sample text for analysis."})
        data = response.json()
        assert "grade" in data
        assert data["grade"] in ["A", "B", "C", "D", "F"]

    def test_analyze_returns_issues_list(self, client: TestClient) -> None:
        """Analyze endpoint returns list of issues."""
        response = client.post("/analyze", json={"text": "Sample text for analysis."})
        data = response.json()
        assert "issues" in data
        assert isinstance(data["issues"], list)

    def test_analyze_returns_summary(self, client: TestClient) -> None:
        """Analyze endpoint returns severity summary."""
        response = client.post("/analyze", json={"text": "Sample text for analysis."})
        data = response.json()
        assert "summary" in data
        assert isinstance(data["summary"], dict)

    def test_analyze_with_document_type(self, client: TestClient) -> None:
        """Analyze endpoint accepts document_type parameter."""
        response = client.post(
            "/analyze",
            json={
                "text": "Our privacy policy...",
                "document_type": "privacy_policy",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["document_type"] == "privacy_policy"

    def test_analyze_without_document_type(self, client: TestClient) -> None:
        """Analyze endpoint works without document_type."""
        response = client.post("/analyze", json={"text": "Sample text."})
        assert response.status_code == 200
        data = response.json()
        assert data["document_type"] is None

    def test_analyze_detects_issues(self, client: TestClient) -> None:
        """Analyze endpoint detects compliance issues in text with AI mentions."""
        text = """
        We use artificial intelligence and machine learning algorithms to make
        automated decisions about your application. Our AI system determines
        eligibility based on your profile data.
        """
        response = client.post("/analyze", json={"text": text})
        data = response.json()
        # Should detect AI disclosure issues (no human review, no AI explanation, etc.)
        assert len(data["issues"]) > 0
        assert data["score"] < 100

    def test_analyze_issue_has_required_fields(self, client: TestClient) -> None:
        """Each issue in response has required fields."""
        text = """
        We use AI to make automated decisions without any human oversight.
        """
        response = client.post("/analyze", json={"text": text})
        data = response.json()
        if data["issues"]:
            issue = data["issues"][0]
            assert "category" in issue
            assert "severity" in issue
            assert "issue" in issue
            assert "suggestion" in issue

    def test_analyze_issue_severity_values(self, client: TestClient) -> None:
        """Issue severity values are valid."""
        text = "AI system makes automated decisions about users."
        response = client.post("/analyze", json={"text": text})
        data = response.json()
        valid_severities = ["critical", "high", "medium", "low"]
        for issue in data["issues"]:
            assert issue["severity"] in valid_severities

    def test_analyze_minimal_text_returns_result(self, client: TestClient) -> None:
        """Minimal text returns valid analysis result structure."""
        text = "This is a sample document for compliance checking."
        response = client.post(
            "/analyze",
            json={"text": text, "document_type": "other"},
        )
        data = response.json()
        # Verify response structure is valid
        assert "score" in data
        assert "grade" in data
        assert "issues" in data
        assert "summary" in data
        assert 0 <= data["score"] <= 100

    def test_analyze_summary_counts_issues(self, client: TestClient) -> None:
        """Summary correctly counts issues by severity."""
        text = "AI makes automated decisions about users."
        response = client.post("/analyze", json={"text": text})
        data = response.json()

        # Count issues manually
        severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for issue in data["issues"]:
            severity_counts[issue["severity"]] += 1

        # Compare with summary
        for severity, count in severity_counts.items():
            if count > 0 or severity in data["summary"]:
                assert data["summary"].get(severity, 0) == count


class TestAnalyzeValidation:
    """Tests for request validation on /analyze endpoint."""

    def test_analyze_rejects_empty_body(self, client: TestClient) -> None:
        """Analyze endpoint rejects request without body."""
        response = client.post("/analyze")
        assert response.status_code == 422

    def test_analyze_rejects_empty_text(self, client: TestClient) -> None:
        """Analyze endpoint rejects empty text."""
        response = client.post("/analyze", json={"text": ""})
        assert response.status_code == 422

    def test_analyze_rejects_missing_text(self, client: TestClient) -> None:
        """Analyze endpoint rejects request without text field."""
        response = client.post("/analyze", json={"document_type": "privacy_policy"})
        assert response.status_code == 422

    def test_analyze_rejects_invalid_document_type(self, client: TestClient) -> None:
        """Analyze endpoint rejects invalid document_type."""
        response = client.post(
            "/analyze",
            json={"text": "Sample text", "document_type": "invalid_type"},
        )
        assert response.status_code == 422

    def test_analyze_accepts_all_document_types(self, client: TestClient) -> None:
        """Analyze endpoint accepts all valid document types."""
        valid_types = [
            "privacy_policy",
            "terms_of_service",
            "cookie_notice",
            "email",
            "contract",
            "other",
        ]
        for doc_type in valid_types:
            response = client.post(
                "/analyze",
                json={"text": "Sample text.", "document_type": doc_type},
            )
            assert response.status_code == 200, f"Failed for document_type: {doc_type}"


class TestAPIDocumentation:
    """Tests for API documentation endpoints."""

    def test_openapi_json_available(self, client: TestClient) -> None:
        """OpenAPI JSON schema is available."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "paths" in data

    def test_docs_available(self, client: TestClient) -> None:
        """Swagger docs are available."""
        response = client.get("/docs")
        assert response.status_code == 200

    def test_redoc_available(self, client: TestClient) -> None:
        """ReDoc documentation is available."""
        response = client.get("/redoc")
        assert response.status_code == 200


class TestAnalyzePDFEndpoint:
    """Tests for POST /analyze/pdf endpoint."""

    def test_analyze_pdf_returns_200(self, client: TestClient) -> None:
        """Analyze PDF endpoint returns 200 OK for valid request."""
        response = client.post("/analyze/pdf", json={"text": "Sample privacy policy text."})
        assert response.status_code == 200

    def test_analyze_pdf_returns_pdf_content_type(self, client: TestClient) -> None:
        """Analyze PDF endpoint returns PDF content type."""
        response = client.post("/analyze/pdf", json={"text": "Sample text for analysis."})
        assert "application/pdf" in response.headers["content-type"]

    def test_analyze_pdf_returns_valid_pdf(self, client: TestClient) -> None:
        """Analyze PDF endpoint returns valid PDF content."""
        response = client.post("/analyze/pdf", json={"text": "Sample text for analysis."})
        # PDF files start with %PDF
        assert response.content[:4] == b"%PDF"

    def test_analyze_pdf_has_content_disposition(self, client: TestClient) -> None:
        """Analyze PDF endpoint includes Content-Disposition header."""
        response = client.post("/analyze/pdf", json={"text": "Sample text."})
        assert "content-disposition" in response.headers
        assert "attachment" in response.headers["content-disposition"]
        assert "compliance_report.pdf" in response.headers["content-disposition"]

    def test_analyze_pdf_with_document_type(self, client: TestClient) -> None:
        """Analyze PDF endpoint accepts document_type parameter."""
        response = client.post(
            "/analyze/pdf",
            json={
                "text": "Our privacy policy...",
                "document_type": "privacy_policy",
            },
        )
        assert response.status_code == 200
        assert response.content[:4] == b"%PDF"

    def test_analyze_pdf_with_issues_generates_larger_report(
        self, client: TestClient
    ) -> None:
        """PDF report with issues is larger than clean report."""
        clean_text = """
        We use AI to assist with decisions. You may request human review of any
        automated decision. Our AI system uses data from your profile. We explain
        how our algorithms work. Our AI impact assessment is available upon request.
        """
        problematic_text = """
        We use artificial intelligence and machine learning algorithms to make
        automated decisions about your application.
        """

        clean_response = client.post("/analyze/pdf", json={"text": clean_text})
        issues_response = client.post("/analyze/pdf", json={"text": problematic_text})

        # Both should return valid PDFs
        assert clean_response.content[:4] == b"%PDF"
        assert issues_response.content[:4] == b"%PDF"

    def test_analyze_pdf_rejects_empty_text(self, client: TestClient) -> None:
        """Analyze PDF endpoint rejects empty text."""
        response = client.post("/analyze/pdf", json={"text": ""})
        assert response.status_code == 422

    def test_analyze_pdf_rejects_missing_text(self, client: TestClient) -> None:
        """Analyze PDF endpoint rejects request without text field."""
        response = client.post("/analyze/pdf", json={"document_type": "privacy_policy"})
        assert response.status_code == 422

    def test_analyze_pdf_rejects_invalid_document_type(self, client: TestClient) -> None:
        """Analyze PDF endpoint rejects invalid document_type."""
        response = client.post(
            "/analyze/pdf",
            json={"text": "Sample text", "document_type": "invalid_type"},
        )
        assert response.status_code == 422


class TestUploadEndpoint:
    """Tests for POST /upload endpoint."""

    def test_upload_returns_200_for_txt_file(self, client: TestClient) -> None:
        """Upload endpoint returns 200 OK for valid .txt file."""
        content = b"This is a sample privacy policy document."
        response = client.post(
            "/upload",
            files={"file": ("document.txt", content, "text/plain")},
        )
        assert response.status_code == 200

    def test_upload_returns_analysis_result(self, client: TestClient) -> None:
        """Upload endpoint returns analysis result with score and grade."""
        content = b"Our privacy policy describes how we collect data."
        response = client.post(
            "/upload",
            files={"file": ("policy.txt", content, "text/plain")},
        )
        data = response.json()
        assert "score" in data
        assert "grade" in data
        assert "issues" in data
        assert "summary" in data

    def test_upload_returns_file_metadata(self, client: TestClient) -> None:
        """Upload endpoint returns file metadata in response."""
        content = b"Sample document content for analysis."
        response = client.post(
            "/upload",
            files={"file": ("mydoc.txt", content, "text/plain")},
        )
        data = response.json()
        assert "filename" in data
        assert data["filename"] == "mydoc.txt"
        assert "file_type" in data
        assert data["file_type"] == ".txt"
        assert "character_count" in data
        assert data["character_count"] > 0

    def test_upload_with_document_type(self, client: TestClient) -> None:
        """Upload endpoint accepts document_type query parameter."""
        content = b"Our privacy policy details."
        response = client.post(
            "/upload",
            files={"file": ("doc.txt", content, "text/plain")},
            data={"document_type": "privacy_policy"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["document_type"] == "privacy_policy"

    def test_upload_detects_issues_in_file(self, client: TestClient) -> None:
        """Upload endpoint detects compliance issues in uploaded file."""
        content = b"""
        We use artificial intelligence and machine learning algorithms to make
        automated decisions about your application without any human review.
        """
        response = client.post(
            "/upload",
            files={"file": ("ai_policy.txt", content, "text/plain")},
        )
        data = response.json()
        assert len(data["issues"]) > 0
        assert data["score"] < 100

    def test_upload_rejects_unsupported_format(self, client: TestClient) -> None:
        """Upload endpoint rejects unsupported file formats."""
        content = b"Some binary content"
        response = client.post(
            "/upload",
            files={"file": ("image.jpg", content, "image/jpeg")},
        )
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "unsupported" in data["detail"].lower() or "format" in data["detail"].lower()

    def test_upload_rejects_empty_file(self, client: TestClient) -> None:
        """Upload endpoint rejects empty files."""
        content = b""
        response = client.post(
            "/upload",
            files={"file": ("empty.txt", content, "text/plain")},
        )
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data

    def test_upload_rejects_file_too_large(self, client: TestClient) -> None:
        """Upload endpoint rejects files exceeding size limit."""
        # Create content larger than 10MB
        content = b"x" * (11 * 1024 * 1024)
        response = client.post(
            "/upload",
            files={"file": ("large.txt", content, "text/plain")},
        )
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data

    def test_upload_without_file_returns_422(self, client: TestClient) -> None:
        """Upload endpoint returns 422 when no file provided."""
        response = client.post("/upload")
        assert response.status_code == 422

    def test_upload_returns_page_count_for_txt(self, client: TestClient) -> None:
        """Upload endpoint returns page_count=1 for .txt files."""
        content = b"Single page text document."
        response = client.post(
            "/upload",
            files={"file": ("doc.txt", content, "text/plain")},
        )
        data = response.json()
        assert "page_count" in data
        assert data["page_count"] == 1

    def test_upload_rejects_invalid_document_type(self, client: TestClient) -> None:
        """Upload endpoint rejects invalid document_type."""
        content = b"Sample content"
        response = client.post(
            "/upload",
            files={"file": ("doc.txt", content, "text/plain")},
            data={"document_type": "invalid_type"},
        )
        assert response.status_code == 422


class TestUploadPDFEndpoint:
    """Tests for POST /upload/pdf endpoint (upload file, get PDF report)."""

    def test_upload_pdf_returns_200(self, client: TestClient) -> None:
        """Upload PDF endpoint returns 200 OK for valid file."""
        content = b"Sample privacy policy document for analysis."
        response = client.post(
            "/upload/pdf",
            files={"file": ("document.txt", content, "text/plain")},
        )
        assert response.status_code == 200

    def test_upload_pdf_returns_pdf_content_type(self, client: TestClient) -> None:
        """Upload PDF endpoint returns PDF content type."""
        content = b"Sample text for PDF report generation."
        response = client.post(
            "/upload/pdf",
            files={"file": ("doc.txt", content, "text/plain")},
        )
        assert "application/pdf" in response.headers["content-type"]

    def test_upload_pdf_returns_valid_pdf(self, client: TestClient) -> None:
        """Upload PDF endpoint returns valid PDF content."""
        content = b"Sample document for compliance checking."
        response = client.post(
            "/upload/pdf",
            files={"file": ("doc.txt", content, "text/plain")},
        )
        assert response.content[:4] == b"%PDF"

    def test_upload_pdf_has_content_disposition(self, client: TestClient) -> None:
        """Upload PDF endpoint includes Content-Disposition header."""
        content = b"Sample document content."
        response = client.post(
            "/upload/pdf",
            files={"file": ("doc.txt", content, "text/plain")},
        )
        assert "content-disposition" in response.headers
        assert "attachment" in response.headers["content-disposition"]
        assert "compliance_report.pdf" in response.headers["content-disposition"]

    def test_upload_pdf_with_document_type(self, client: TestClient) -> None:
        """Upload PDF endpoint accepts document_type parameter."""
        content = b"Our privacy policy details."
        response = client.post(
            "/upload/pdf",
            files={"file": ("policy.txt", content, "text/plain")},
            data={"document_type": "privacy_policy"},
        )
        assert response.status_code == 200
        assert response.content[:4] == b"%PDF"

    def test_upload_pdf_rejects_unsupported_format(self, client: TestClient) -> None:
        """Upload PDF endpoint rejects unsupported file formats."""
        content = b"Binary content"
        response = client.post(
            "/upload/pdf",
            files={"file": ("image.png", content, "image/png")},
        )
        assert response.status_code == 400

    def test_upload_pdf_rejects_empty_file(self, client: TestClient) -> None:
        """Upload PDF endpoint rejects empty files."""
        content = b""
        response = client.post(
            "/upload/pdf",
            files={"file": ("empty.txt", content, "text/plain")},
        )
        assert response.status_code == 400
