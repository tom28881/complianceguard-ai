# ARCHITECTURE.md - ComplianceGuard AI Technical Design

## 1. System Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              CLIENT                                      │
│                  (Web UI / API Consumer / CLI)                          │
└────────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         ADAPTERS LAYER                                   │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────────┐  │
│  │   FastAPI       │  │  PDF Reporter   │  │  File Parser            │  │
│  │   /analyze      │  │  ReportLab      │  │  (.txt, .pdf, .docx)    │  │
│  │   /analyze/pdf  │  │                 │  │                         │  │
│  └────────┬────────┘  └────────┬────────┘  └────────────┬────────────┘  │
└───────────┼────────────────────┼────────────────────────┼───────────────┘
            │                    │                        │
            ▼                    ▼                        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           CORE LAYER                                     │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                    ComplianceAnalyzer                            │    │
│  │    - Orchestrates detection pipeline                            │    │
│  │    - Aggregates results from all detectors                      │    │
│  └───────────────────────────┬─────────────────────────────────────┘    │
│                              │                                          │
│                              ▼                                          │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                 DETECTORS (Protocol Pattern)                     │    │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌───────────┐  │    │
│  │  │ AIDisclosure│ │ DataConsent │ │ PrivacyPolicy│ │ Cookie    │  │    │
│  │  │ Detector    │ │ Detector    │ │ Detector     │ │ Detector  │  │    │
│  │  └─────────────┘ └─────────────┘ └─────────────┘ └───────────┘  │    │
│  │  ┌─────────────┐                                                │    │
│  │  │ GDPR        │                                                │    │
│  │  │ Detector    │                                                │    │
│  │  └─────────────┘                                                │    │
│  └───────────────────────────┬─────────────────────────────────────┘    │
│                              │                                          │
│                              ▼                                          │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                      ComplianceScorer                            │    │
│  │    - Calculates overall score (0-100)                           │    │
│  │    - Assigns grade (A-F)                                        │    │
│  │    - Weights by severity and category                           │    │
│  └─────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           DATA LAYER                                     │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │              /data/compliance_rules/*.json                       │    │
│  │    - ai_disclosure.json                                         │    │
│  │    - data_consent.json                                          │    │
│  │    - privacy_policy.json                                        │    │
│  │    - cookie_compliance.json                                     │    │
│  │    - gdpr.json                                                  │    │
│  └─────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Directory Structure

```
complianceguard/
├── src/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── models.py           # Domain models (Pydantic)
│   │   ├── protocols.py        # Detector protocol interface
│   │   ├── analyzer.py         # ComplianceAnalyzer orchestrator
│   │   ├── scorer.py           # ComplianceScorer
│   │   └── detectors/
│   │       ├── __init__.py
│   │       ├── base.py         # BaseDetector with common logic
│   │       ├── ai_disclosure.py
│   │       ├── data_consent.py
│   │       ├── privacy_policy.py
│   │       ├── cookie_compliance.py
│   │       └── gdpr.py
│   ├── adapters/
│   │   ├── __init__.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── main.py         # FastAPI app factory
│   │   │   ├── routes.py       # API endpoints
│   │   │   └── schemas.py      # Request/Response schemas
│   │   ├── reports/
│   │   │   ├── __init__.py
│   │   │   └── pdf_generator.py
│   │   └── parsers/
│   │       ├── __init__.py
│   │       └── file_parser.py  # .txt, .pdf, .docx parsing
│   └── config.py               # Settings from ENV
├── data/
│   └── compliance_rules/
│       ├── ai_disclosure.json
│       ├── data_consent.json
│       ├── privacy_policy.json
│       ├── cookie_compliance.json
│       └── gdpr.json
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Shared fixtures
│   ├── unit/
│   │   ├── __init__.py
│   │   ├── test_models.py
│   │   ├── test_analyzer.py
│   │   ├── test_scorer.py
│   │   └── detectors/
│   │       ├── __init__.py
│   │       ├── test_ai_disclosure.py
│   │       ├── test_data_consent.py
│   │       ├── test_privacy_policy.py
│   │       ├── test_cookie_compliance.py
│   │       └── test_gdpr.py
│   ├── integration/
│   │   ├── __init__.py
│   │   └── test_api.py
│   └── e2e/
│       ├── __init__.py
│       └── test_full_flow.py   # Playwright tests
├── requirements.txt
├── requirements-dev.txt
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml              # Ruff, mypy config
├── SPEC.md
├── ARCHITECTURE.md
├── STANDARDS.md
└── README.md
```

---

## 3. Data Flow

### 3.1 Analysis Request Flow

```
1. Client sends POST /analyze with text content
   │
   ▼
2. FastAPI validates request via Pydantic schema (AnalyzeRequest)
   │
   ▼
3. ComplianceAnalyzer.analyze(text, document_type) called
   │
   ├──▶ 3a. Load all registered detectors
   │
   ├──▶ 3b. For each detector:
   │         detector.detect(text) → List[ComplianceIssue]
   │
   ├──▶ 3c. Aggregate all issues
   │
   ▼
4. ComplianceScorer.calculate(issues) → score, grade
   │
   ▼
5. Build AnalysisResult with issues, score, grade, summary
   │
   ▼
6. Return JSON response to client
```

### 3.2 PDF Report Flow

```
1. Client sends POST /analyze/pdf with text content
   │
   ▼
2. Same analysis flow as above (steps 2-5)
   │
   ▼
3. PDFGenerator.generate(analysis_result) → BytesIO
   │
   ▼
4. Return PDF as StreamingResponse
```

---

## 4. Core Interfaces (Protocols)

### 4.1 Detector Protocol

```python
from typing import Protocol, List
from src.core.models import ComplianceIssue

class ComplianceDetector(Protocol):
    """Protocol for all compliance detectors."""

    @property
    def category(self) -> str:
        """Return detector category (e.g., 'ai_disclosure')."""
        ...

    def detect(self, text: str) -> List[ComplianceIssue]:
        """Analyze text and return list of compliance issues."""
        ...
```

### 4.2 Domain Models

```python
from enum import Enum
from pydantic import BaseModel
from typing import List, Optional

class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class ComplianceIssue(BaseModel):
    """Represents a single compliance issue found in text."""
    category: str
    severity: Severity
    issue: str
    text_match: Optional[str] = None
    line_number: Optional[int] = None
    suggestion: str

class AnalysisResult(BaseModel):
    """Complete analysis result."""
    score: int  # 0-100
    grade: str  # A-F
    issues: List[ComplianceIssue]
    summary: dict  # {critical: 0, high: 2, ...}
    document_type: Optional[str] = None
```

---

## 5. Technology Stack & Justification

| Component | Library | Version | Justification |
|-----------|---------|---------|---------------|
| **Web Framework** | FastAPI | 0.109+ | Async, automatic OpenAPI docs, Pydantic integration, production-ready |
| **Validation** | Pydantic | 2.5+ | Type-safe validation, JSON serialization, already part of FastAPI |
| **PDF Generation** | ReportLab | 4.0+ | Industry standard, no external dependencies, full control over layout |
| **File Parsing** | python-docx | 0.8+ | Microsoft Word document support |
| **File Parsing** | PyPDF2 | 3.0+ | PDF text extraction |
| **Testing** | pytest | 8.0+ | Standard Python testing, fixtures, parametrize |
| **E2E Testing** | Playwright | 1.40+ | Modern browser automation, async support |
| **Linting** | Ruff | 0.1+ | Fast, all-in-one linter (replaces flake8, isort, black) |
| **Type Checking** | mypy | 1.8+ | Static type analysis |
| **Server** | Uvicorn | 0.27+ | ASGI server for FastAPI |

### Why NOT LLM-based detection?
- **Cost**: Each API call costs money, not scalable at $19/mo price point
- **Latency**: LLM calls add 1-5s, rule-based is <100ms
- **Predictability**: Rules give consistent, explainable results
- **Simplicity**: No model management, no prompt engineering
- **Privacy**: No customer data sent to third parties

---

## 6. Compliance Rules Schema

Each detector loads rules from JSON files:

```json
{
  "category": "ai_disclosure",
  "version": "1.0.0",
  "rules": [
    {
      "id": "ai_001",
      "name": "Missing AI Usage Disclosure",
      "description": "Document should disclose use of AI/automated systems",
      "severity": "high",
      "type": "absence",
      "context_patterns": [
        "artificial intelligence",
        "AI system",
        "automated decision",
        "machine learning",
        "algorithmic"
      ],
      "required_phrases": [
        "uses artificial intelligence",
        "employs automated",
        "AI-assisted",
        "algorithmic processing"
      ],
      "suggestion": "Add disclosure: 'This [service/process] uses artificial intelligence to [purpose]. You have the right to request human review of any automated decision.'"
    },
    {
      "id": "ai_002",
      "name": "No Human Review Option",
      "description": "AI decisions should offer human review option",
      "severity": "critical",
      "type": "absence",
      "context_patterns": [
        "automated decision",
        "AI determines",
        "algorithm decides"
      ],
      "required_phrases": [
        "human review",
        "manual review",
        "appeal",
        "contest the decision"
      ],
      "suggestion": "Add: 'You may request human review of any automated decision by contacting [contact method].'"
    }
  ]
}
```

### Rule Types:
- **`absence`**: Flag if required phrases are missing when context patterns are found
- **`presence`**: Flag if problematic patterns are found
- **`structure`**: Check for required sections (e.g., privacy policy must have "Data Collection" section)

---

## 7. Scoring Algorithm

```python
# Severity weights
SEVERITY_WEIGHTS = {
    "critical": 25,
    "high": 15,
    "medium": 8,
    "low": 3
}

# Max possible deductions per category (prevents single category dominating)
MAX_CATEGORY_DEDUCTION = 30

def calculate_score(issues: List[ComplianceIssue]) -> int:
    """Calculate compliance score (0-100, higher is better)."""
    base_score = 100

    # Group issues by category
    by_category = group_by(issues, key=lambda i: i.category)

    for category, category_issues in by_category.items():
        category_deduction = sum(
            SEVERITY_WEIGHTS[issue.severity]
            for issue in category_issues
        )
        # Cap deduction per category
        base_score -= min(category_deduction, MAX_CATEGORY_DEDUCTION)

    return max(0, base_score)

def score_to_grade(score: int) -> str:
    """Convert numeric score to letter grade."""
    if score >= 90: return "A"
    if score >= 80: return "B"
    if score >= 70: return "C"
    if score >= 60: return "D"
    return "F"
```

---

## 8. Error Handling Strategy

```python
# Custom exceptions in src/core/exceptions.py
class ComplianceGuardError(Exception):
    """Base exception for all ComplianceGuard errors."""
    pass

class RuleLoadError(ComplianceGuardError):
    """Failed to load compliance rules."""
    pass

class DetectorError(ComplianceGuardError):
    """Error during detection process."""
    pass

class FileParseError(ComplianceGuardError):
    """Failed to parse input file."""
    pass
```

All errors logged with `structlog` for structured logging:

```python
import structlog

logger = structlog.get_logger()

try:
    result = detector.detect(text)
except Exception as e:
    logger.error(
        "detector_failed",
        detector=detector.category,
        error=str(e),
        text_length=len(text)
    )
    raise DetectorError(f"Detector {detector.category} failed: {e}") from e
```

---

## 9. Configuration (Environment Variables)

```python
# src/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings loaded from environment."""

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = False

    # Rate limiting
    rate_limit_per_minute: int = 60

    # File upload
    max_file_size_mb: int = 10
    allowed_extensions: list[str] = [".txt", ".pdf", ".docx"]

    # Rules
    rules_directory: str = "data/compliance_rules"

    class Config:
        env_prefix = "CG_"
        env_file = ".env"
```

---

## 10. Testing Strategy

### 10.1 Unit Tests (TDD Priority)
- Each detector tested in isolation
- Mock rule files for predictable tests
- 100% coverage on core business logic

### 10.2 Integration Tests
- API endpoint tests with TestClient
- Full request/response validation

### 10.3 E2E Tests (Playwright)
- Upload document → Get report flow
- PDF download verification

### Test Data
```
tests/
├── fixtures/
│   ├── sample_privacy_policy_good.txt
│   ├── sample_privacy_policy_bad.txt
│   ├── sample_terms_of_service.txt
│   └── sample_cookie_notice.txt
```

---

## 11. Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Render.com                              │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                    Docker Container                      │   │
│  │  ┌─────────────┐    ┌─────────────────────────────────┐ │   │
│  │  │   Uvicorn   │────│      FastAPI Application        │ │   │
│  │  │   :8000     │    │                                 │ │   │
│  │  └─────────────┘    └─────────────────────────────────┘ │   │
│  │                                                          │   │
│  │  Volume: /data/compliance_rules (JSON rules)            │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

**No database required for MVP** - stateless API, rules in JSON files.

---

## 12. Security Considerations

1. **Input Validation**: All inputs via Pydantic models
2. **File Upload**:
   - Max 10MB file size
   - Whitelist extensions only
   - Content-type verification
3. **Rate Limiting**: 60 requests/minute per IP
4. **No Data Storage**: Documents are processed in memory, never stored
5. **HTTPS Only**: Enforced at Render.com level

---

## 13. Implementation Order (TDD)

| Order | Component | Depends On |
|-------|-----------|------------|
| 1 | `models.py` | - |
| 2 | `protocols.py` | models |
| 3 | `scorer.py` | models |
| 4 | `base.py` (BaseDetector) | models, protocols |
| 5 | `ai_disclosure.py` detector | base |
| 6 | Other detectors | base |
| 7 | `analyzer.py` | detectors, scorer |
| 8 | API routes | analyzer |
| 9 | PDF generator | models |
| 10 | File parsers | - |

---

## 14. Quality Gates

Before any PR merge:
- [ ] `pytest` passes (100% on new code)
- [ ] `ruff check .` passes
- [ ] `mypy . --ignore-missing-imports` passes
- [ ] No `# type: ignore` without justification
- [ ] All public functions have docstrings
- [ ] Architecture decision documented if changed

---

**Document Version**: 1.0
**Last Updated**: 2026-01-21
**Project**: ComplianceGuard AI
