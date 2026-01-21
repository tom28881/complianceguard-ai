# ComplianceGuard AI

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://img.shields.io/badge/tests-pytest-brightgreen.svg)](https://pytest.org/)

**AI-Powered Compliance Scanner for GDPR, AI Act, and Privacy Regulations**

ComplianceGuard AI helps small and medium businesses ensure their documents, privacy policies, and web content meet regulatory requirements. Get instant compliance scores, detailed issue reports, and actionable recommendations - at a fraction of enterprise pricing.

---

## Table of Contents

- [Why ComplianceGuard AI](#why-complianceguard-ai)
- [Quick Start](#quick-start)
- [API Documentation](#api-documentation)
- [File Upload](#file-upload)
- [Configuration](#configuration)
- [Development Setup](#development-setup)
- [Testing](#testing)
- [Docker Deployment](#docker-deployment)
- [Project Structure](#project-structure)
- [License](#license)

---

## Why ComplianceGuard AI

| Feature | ComplianceGuard AI | Enterprise Tools |
|---------|-------------------|------------------|
| **Price** | $19-49/month | $500+/month |
| **Setup Time** | 5 minutes | Days/Weeks |
| **API Access** | Included | Often extra |
| **PDF Reports** | Included | Premium feature |

### Compliance Categories

ComplianceGuard AI scans for issues across 5 compliance domains with 40 rules:

| Category | Rules | Examples |
|----------|-------|----------|
| **AI Disclosure** | ai_001 - ai_008 | AI decision transparency, automated processing notices |
| **Data Consent** | dc_001 - dc_008 | Consent mechanisms, opt-out options, data collection clarity |
| **Privacy Policy** | pp_001 - pp_008 | Data retention, third-party sharing, user rights |
| **Cookie Compliance** | cc_001 - cc_008 | Cookie consent, tracking disclosure, opt-out mechanisms |
| **GDPR** | gdpr_001 - gdpr_008 | Data subject rights, lawful basis, cross-border transfers |

---

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the Server

```bash
uvicorn src.adapters.api.app:app --reload
```

### 3. Analyze Your First Document

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "We collect your data and share it with partners."}'
```

The API is now running at `http://localhost:8000`. Visit `http://localhost:8000/docs` for interactive API documentation.

---

## API Documentation

### Base URL

```
http://localhost:8000
```

### Endpoints Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check and version info |
| `POST` | `/analyze` | Analyze text, return JSON report |
| `POST` | `/analyze/pdf` | Analyze text, return PDF report |
| `POST` | `/upload` | Upload file, return JSON report |
| `POST` | `/upload/pdf` | Upload file, return PDF report |

---

### GET /health

Check API health status.

**Request:**

```bash
curl http://localhost:8000/health
```

**Response:**

```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

---

### POST /analyze

Analyze document text for compliance issues.

**Request:**

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Our website uses cookies to track your behavior. We share your personal information with advertising partners without explicit consent.",
    "document_type": "privacy_policy"
  }'
```

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `text` | string | Yes | Document text to analyze (max 100,000 chars) |
| `document_type` | string | No | One of: `privacy_policy`, `terms_of_service`, `cookie_notice`, `email`, `contract`, `other` |

**Response:**

```json
{
  "score": 72,
  "grade": "C",
  "issues": [
    {
      "category": "data_consent",
      "severity": "high",
      "issue": "Data sharing without explicit consent mechanism",
      "text_match": "share your personal information with advertising partners without explicit consent",
      "line_number": 1,
      "suggestion": "Add clear consent mechanism before sharing personal data with third parties"
    },
    {
      "category": "cookie_compliance",
      "severity": "medium",
      "issue": "Cookie tracking without proper disclosure",
      "text_match": "uses cookies to track your behavior",
      "line_number": 1,
      "suggestion": "Implement cookie consent banner with opt-out option"
    }
  ],
  "summary": {
    "critical": 0,
    "high": 1,
    "medium": 1,
    "low": 0
  },
  "document_type": "privacy_policy"
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `score` | integer | Compliance score from 0-100 (higher is better) |
| `grade` | string | Letter grade: A (90-100), B (80-89), C (70-79), D (60-69), F (0-59) |
| `issues` | array | List of compliance issues found |
| `summary` | object | Count of issues by severity level |
| `document_type` | string | Document type if provided in request |

---

### POST /analyze/pdf

Analyze text and receive a downloadable PDF report.

**Request:**

```bash
curl -X POST http://localhost:8000/analyze/pdf \
  -H "Content-Type: application/json" \
  -d '{"text": "Your privacy policy text here..."}' \
  --output compliance_report.pdf
```

**Response:** Binary PDF file download.

---

### POST /upload

Upload a document file for compliance analysis.

**Supported Formats:** `.txt`, `.pdf`, `.docx`

**Request:**

```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@privacy_policy.pdf" \
  -F "document_type=privacy_policy"
```

**Form Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | file | Yes | Document file (.txt, .pdf, .docx) |
| `document_type` | string | No | Document type classification |

**Response:**

```json
{
  "filename": "privacy_policy.pdf",
  "file_type": ".pdf",
  "page_count": 3,
  "character_count": 4521,
  "score": 85,
  "grade": "B",
  "issues": [...],
  "summary": {
    "critical": 0,
    "high": 0,
    "medium": 2,
    "low": 1
  },
  "document_type": "privacy_policy"
}
```

---

### POST /upload/pdf

Upload a document file and receive a PDF compliance report.

**Request:**

```bash
curl -X POST http://localhost:8000/upload/pdf \
  -F "file=@terms_of_service.docx" \
  -F "document_type=terms_of_service" \
  --output compliance_report.pdf
```

**Response:** Binary PDF file download.

---

## File Upload

### Supported File Formats

| Format | Extension | Max Size |
|--------|-----------|----------|
| Plain Text | `.txt` | 10 MB |
| PDF | `.pdf` | 10 MB |
| Word Document | `.docx` | 10 MB |

### Upload Examples

**Upload a text file:**

```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@cookie_notice.txt"
```

**Upload a PDF with document type:**

```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@gdpr_policy.pdf" \
  -F "document_type=privacy_policy"
```

**Upload and get PDF report:**

```bash
curl -X POST http://localhost:8000/upload/pdf \
  -F "file=@privacy_policy.docx" \
  --output report.pdf
```

---

## Configuration

ComplianceGuard AI is configured via environment variables with the `CG_` prefix.

| Variable | Default | Description |
|----------|---------|-------------|
| `CG_API_HOST` | `0.0.0.0` | API server host address |
| `CG_API_PORT` | `8000` | API server port |
| `CG_DATA_DIR` | `data` | Base data directory |
| `CG_RULES_DIR` | `data/compliance_rules` | Compliance rules directory |
| `CG_MAX_TEXT_LENGTH` | `100000` | Maximum text length for analysis |
| `CG_MAX_FILE_SIZE_MB` | `10` | Maximum upload file size in MB |
| `CG_DEBUG` | `false` | Enable debug mode |
| `CG_RATE_LIMIT` | `60` | API rate limit (requests per minute) |

### Example: Custom Configuration

```bash
export CG_API_PORT=3000
export CG_MAX_FILE_SIZE_MB=20
export CG_DEBUG=true

uvicorn src.adapters.api.app:app --reload
```

---

## Development Setup

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)

### Installation

```bash
# Clone the repository
git clone https://github.com/your-org/complianceguard-ai.git
cd complianceguard-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the development server
uvicorn src.adapters.api.app:app --reload
```

### Code Quality Tools

```bash
# Linting with Ruff
ruff check .

# Type checking with mypy
mypy . --ignore-missing-imports

# Format code (if needed)
ruff check . --fix
```

---

## Testing

### Run All Tests

```bash
pytest
```

### Run with Coverage

```bash
pytest --cov=src --cov-report=html
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest tests/unit/

# Integration tests only
pytest tests/integration/

# Run specific test file
pytest tests/unit/test_analyzer.py

# Run with verbose output
pytest -v
```

### Test Structure

```
tests/
  unit/           # Unit tests for individual components
    detectors/    # Tests for compliance detectors
    parsers/      # Tests for file parsers
  integration/    # API integration tests
  fixtures/       # Test data and fixtures
```

---

## Docker Deployment

### Build and Run

```bash
# Build the image
docker build -t complianceguard .

# Run the container
docker run -p 8000:8000 complianceguard
```

### Docker with Custom Configuration

```bash
docker run -p 8000:8000 \
  -e CG_MAX_FILE_SIZE_MB=20 \
  -e CG_RATE_LIMIT=100 \
  complianceguard
```

### Docker Compose (Optional)

```yaml
version: '3.8'
services:
  complianceguard:
    build: .
    ports:
      - "8000:8000"
    environment:
      - CG_DEBUG=false
      - CG_RATE_LIMIT=60
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### Production Notes

- The Docker image uses a multi-stage build for minimal size
- Runs as non-root user (`cguser`) for security
- Includes built-in health check
- Compatible with cloud platforms (Render, Railway, Fly.io)

---

## Project Structure

```
complianceguard-ai/
  src/
    adapters/
      api/              # FastAPI application
        app.py          # Application factory
        routes.py       # API endpoints
        schemas.py      # Request/response models
        dependencies.py # Dependency injection
      parsers/          # File parsing (.txt, .pdf, .docx)
      reports/          # PDF report generation
    core/
      analyzer.py       # Main compliance analyzer
      detectors/        # Compliance rule detectors
        ai_disclosure.py
        cookie_compliance.py
        data_consent.py
        gdpr.py
        privacy_policy.py
      models.py         # Domain models
      scorer.py         # Scoring algorithm
    config.py           # Configuration management
  data/
    compliance_rules/   # Rule definitions (JSON)
  tests/
    unit/               # Unit tests
    integration/        # API tests
    fixtures/           # Test data
  Dockerfile            # Production container
  requirements.txt      # Python dependencies
  pyproject.toml        # Project metadata
```

---

## Error Handling

### HTTP Status Codes

| Code | Description |
|------|-------------|
| `200` | Success |
| `400` | Bad request (invalid file, unsupported format, file too large) |
| `422` | Validation error (missing required fields, invalid values) |
| `429` | Rate limit exceeded |
| `500` | Internal server error |

### Error Response Format

```json
{
  "detail": "Unsupported file format: .xlsx. Supported formats: .docx, .pdf, .txt"
}
```

---

## Severity Levels

| Level | Score Impact | Description |
|-------|--------------|-------------|
| **Critical** | -25 points | Severe compliance violations requiring immediate attention |
| **High** | -15 points | Significant issues that should be addressed promptly |
| **Medium** | -10 points | Moderate issues that need attention |
| **Low** | -5 points | Minor issues or recommendations |

### Grading Scale

| Grade | Score Range | Interpretation |
|-------|-------------|----------------|
| A | 90-100 | Excellent compliance |
| B | 80-89 | Good compliance, minor improvements needed |
| C | 70-79 | Fair compliance, several issues to address |
| D | 60-69 | Poor compliance, significant work required |
| F | 0-59 | Failing compliance, major overhaul needed |

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes following the code style guidelines
4. Run tests (`pytest`) and linting (`ruff check .`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Support

- **Documentation:** [API Docs](http://localhost:8000/docs) (when server is running)
- **Issues:** GitHub Issues
- **Email:** support@complianceguard.ai

---

Built with FastAPI, Python 3.11+, and ReportLab.
