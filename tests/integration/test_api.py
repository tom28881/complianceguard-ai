"""Integration tests for FastAPI endpoints."""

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

    def test_health_returns_status_healthy(self, client: TestClient) -> None:
        """Health endpoint returns status 'healthy'."""
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "healthy"

    def test_health_returns_version(self, client: TestClient) -> None:
        """Health endpoint includes API version."""
        response = client.get("/health")
        data = response.json()
        assert "version" in data
        assert data["version"] == "1.0.0"


class TestAnalyzeEndpoint:
    """Tests for POST /analyze endpoint."""

    def test_analyze_returns_200_for_valid_request(self, client: TestClient) -> None:
        """Analyze endpoint returns 200 for valid text."""
        response = client.post(
            "/analyze",
            json={"text": "We are looking for a software engineer."},
        )
        assert response.status_code == 200

    def test_analyze_returns_analysis_result(self, client: TestClient) -> None:
        """Analyze endpoint returns AnalysisResult structure."""
        response = client.post(
            "/analyze",
            json={"text": "We are looking for a software engineer."},
        )
        data = response.json()

        # Verify AnalysisResult structure
        assert "text_hash" in data
        assert "overall_score" in data
        assert "detector_results" in data
        assert "summary" in data
        assert "timestamp" in data

    def test_analyze_detects_gender_bias(self, client: TestClient) -> None:
        """Analyze endpoint detects gender-coded language."""
        response = client.post(
            "/analyze",
            json={"text": "We need a rockstar ninja developer who can dominate."},
        )
        data = response.json()

        # Should detect masculine-coded terms
        assert data["overall_score"] < 100
        assert len(data["detector_results"]) > 0

        # Find gender detector result
        gender_result = next(
            (r for r in data["detector_results"] if r["detector_type"] == "gender"),
            None,
        )
        assert gender_result is not None
        assert len(gender_result["flags"]) > 0

    def test_analyze_detects_age_bias(self, client: TestClient) -> None:
        """Analyze endpoint detects age-biased language."""
        response = client.post(
            "/analyze",
            json={"text": "Looking for a digital native, recent graduate only."},
        )
        data = response.json()

        # Find age detector result
        age_result = next(
            (r for r in data["detector_results"] if r["detector_type"] == "age"),
            None,
        )
        assert age_result is not None
        assert len(age_result["flags"]) > 0

    def test_analyze_detects_ability_bias(self, client: TestClient) -> None:
        """Analyze endpoint detects ability-biased language."""
        response = client.post(
            "/analyze",
            json={"text": "Must be able to lift 50 pounds and stand for 8 hours."},
        )
        data = response.json()

        # Find ability detector result
        ability_result = next(
            (r for r in data["detector_results"] if r["detector_type"] == "ability"),
            None,
        )
        assert ability_result is not None
        assert len(ability_result["flags"]) > 0

    def test_analyze_returns_100_for_clean_text(self, client: TestClient) -> None:
        """Analyze endpoint returns 100 score for unbiased text."""
        clean_text = (
            "We are seeking a collaborative team member with strong "
            "communication skills to join our inclusive workplace."
        )
        response = client.post("/analyze", json={"text": clean_text})
        data = response.json()

        assert data["overall_score"] == 100

    def test_analyze_rejects_empty_text(self, client: TestClient) -> None:
        """Analyze endpoint returns 422 for empty text."""
        response = client.post("/analyze", json={"text": ""})
        assert response.status_code == 422

    def test_analyze_rejects_missing_text(self, client: TestClient) -> None:
        """Analyze endpoint returns 422 for missing text field."""
        response = client.post("/analyze", json={})
        assert response.status_code == 422

    def test_analyze_rejects_text_too_long(self, client: TestClient) -> None:
        """Analyze endpoint returns 422 for text exceeding max length."""
        # Default max is 50000 chars
        long_text = "a" * 50001
        response = client.post("/analyze", json={"text": long_text})
        assert response.status_code == 422


class TestOpenAPISchema:
    """Tests for OpenAPI documentation."""

    def test_openapi_schema_available(self, client: TestClient) -> None:
        """OpenAPI schema is accessible at /openapi.json."""
        response = client.get("/openapi.json")
        assert response.status_code == 200

    def test_openapi_schema_has_correct_title(self, client: TestClient) -> None:
        """OpenAPI schema has correct API title."""
        response = client.get("/openapi.json")
        data = response.json()
        assert data["info"]["title"] == "FairHire AI"

    def test_docs_endpoint_available(self, client: TestClient) -> None:
        """Swagger UI is accessible at /docs."""
        response = client.get("/docs")
        assert response.status_code == 200


class TestAnalyzePdfEndpoint:
    """Tests for POST /analyze/pdf endpoint."""

    def test_analyze_pdf_returns_200_for_valid_request(self, client: TestClient) -> None:
        """PDF endpoint returns 200 for valid text."""
        response = client.post(
            "/analyze/pdf",
            json={"text": "We are looking for a software engineer."},
        )
        assert response.status_code == 200

    def test_analyze_pdf_returns_pdf_content_type(self, client: TestClient) -> None:
        """PDF endpoint returns application/pdf content type."""
        response = client.post(
            "/analyze/pdf",
            json={"text": "We are looking for a software engineer."},
        )
        assert response.headers["content-type"] == "application/pdf"

    def test_analyze_pdf_returns_valid_pdf_bytes(self, client: TestClient) -> None:
        """PDF endpoint returns valid PDF file."""
        response = client.post(
            "/analyze/pdf",
            json={"text": "We are looking for a software engineer."},
        )
        # PDF files start with %PDF
        assert response.content.startswith(b"%PDF")

    def test_analyze_pdf_has_content_disposition_header(self, client: TestClient) -> None:
        """PDF endpoint includes content-disposition header for download."""
        response = client.post(
            "/analyze/pdf",
            json={"text": "We are looking for a software engineer."},
        )
        assert "content-disposition" in response.headers
        assert "attachment" in response.headers["content-disposition"]
        assert "fairhire_report.pdf" in response.headers["content-disposition"]

    def test_analyze_pdf_rejects_empty_text(self, client: TestClient) -> None:
        """PDF endpoint returns 422 for empty text."""
        response = client.post("/analyze/pdf", json={"text": ""})
        assert response.status_code == 422

    def test_analyze_pdf_rejects_missing_text(self, client: TestClient) -> None:
        """PDF endpoint returns 422 for missing text field."""
        response = client.post("/analyze/pdf", json={})
        assert response.status_code == 422

    def test_analyze_pdf_for_biased_text_produces_larger_pdf(
        self, client: TestClient
    ) -> None:
        """PDF for biased text is larger (more content) than clean text."""
        clean_response = client.post(
            "/analyze/pdf",
            json={"text": "We seek a collaborative team member."},
        )
        biased_response = client.post(
            "/analyze/pdf",
            json={
                "text": "We need a rockstar ninja who can dominate and crush it. "
                "Digital natives only. Must be able to lift 50 pounds."
            },
        )
        # Biased text should produce more report content
        assert len(biased_response.content) > len(clean_response.content)


class TestFrontendEndpoint:
    """Tests for frontend static file serving."""

    def test_root_returns_200(self, client: TestClient) -> None:
        """Root endpoint returns 200 OK."""
        response = client.get("/")
        assert response.status_code == 200

    def test_root_returns_html(self, client: TestClient) -> None:
        """Root endpoint returns HTML content."""
        response = client.get("/")
        assert "text/html" in response.headers["content-type"]

    def test_root_contains_fairhire_title(self, client: TestClient) -> None:
        """Root endpoint HTML contains FairHire title."""
        response = client.get("/")
        assert b"FairHire AI" in response.content
