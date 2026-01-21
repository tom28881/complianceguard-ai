# ARCHITECTURE.md - FairHire AI Technical Design

## 1. System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         FairHire AI                             │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────────┐ │
│  │   Web UI    │    │  REST API   │    │   CLI (dev only)    │ │
│  │  (FastAPI)  │    │  (FastAPI)  │    │                     │ │
│  └──────┬──────┘    └──────┬──────┘    └──────────┬──────────┘ │
│         │                  │                      │             │
│         └──────────────────┼──────────────────────┘             │
│                            ▼                                    │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    CORE DOMAIN LAYER                        ││
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐ ││
│  │  │ BiasAnalyzer    │  │ ReportGenerator │  │ Suggestions │ ││
│  │  │ - GenderBias    │  │ - PDF           │  │ Generator   │ ││
│  │  │ - AgeBias       │  │ - HTML          │  │             │ ││
│  │  │ - AbilityBias   │  │ - JSON          │  │             │ ││
│  │  └─────────────────┘  └─────────────────┘  └─────────────┘ ││
│  └─────────────────────────────────────────────────────────────┘│
│                            │                                    │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    INFRASTRUCTURE LAYER                     ││
│  │  ┌─────────────────┐  ┌─────────────────┐                  ││
│  │  │ Word Lists      │  │ Config Manager  │                  ││
│  │  │ (JSON assets)   │  │ (ENV-based)     │                  ││
│  │  └─────────────────┘  └─────────────────┘                  ││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

## 2. Directory Structure

```
fairhire/
├── src/
│   ├── core/                    # Business logic (framework-agnostic)
│   │   ├── __init__.py
│   │   ├── analyzer.py          # Main BiasAnalyzer orchestrator
│   │   ├── detectors/
│   │   │   ├── __init__.py
│   │   │   ├── base.py          # Abstract BiasDetector interface
│   │   │   ├── gender.py        # GenderBiasDetector
│   │   │   ├── age.py           # AgeBiasDetector
│   │   │   └── ability.py       # AbilityBiasDetector
│   │   ├── models.py            # Pydantic domain models
│   │   ├── scorer.py            # Scoring logic (0-100)
│   │   └── suggestions.py       # Neutral alternative generator
│   │
│   ├── adapters/                # External interfaces
│   │   ├── __init__.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── main.py          # FastAPI app factory
│   │   │   ├── routes.py        # API endpoints
│   │   │   └── schemas.py       # Request/Response Pydantic models
│   │   └── reports/
│   │       ├── __init__.py
│   │       ├── pdf_generator.py
│   │       └── html_generator.py
│   │
│   └── config.py                # Configuration from ENV
│
├── data/
│   ├── wordlists/
│   │   ├── gender_coded.json    # Masculine/feminine coded words
│   │   ├── age_bias.json        # Age-related bias terms
│   │   └── ability_bias.json    # Ableist language terms
│   └── alternatives.json        # Neutral replacement suggestions
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # Pytest fixtures
│   ├── unit/
│   │   ├── test_analyzer.py
│   │   ├── test_gender_detector.py
│   │   ├── test_age_detector.py
│   │   ├── test_ability_detector.py
│   │   └── test_scorer.py
│   └── integration/
│       └── test_api.py          # E2E API tests
│
├── requirements.txt
├── pyproject.toml
├── Dockerfile
├── .env.example
└── README.md
```

## 3. Core Interfaces (Contracts)

### 3.1 BiasDetector Protocol

```python
from abc import ABC, abstractmethod
from typing import Protocol
from .models import BiasFlag, DetectorResult

class BiasDetector(Protocol):
    """Interface for all bias detection strategies."""

    @property
    def detector_type(self) -> str:
        """Returns detector identifier (e.g., 'gender', 'age')."""
        ...

    def detect(self, text: str) -> DetectorResult:
        """
        Analyze text and return detected bias flags.

        Args:
            text: Job description text to analyze

        Returns:
            DetectorResult with list of BiasFlags and metadata
        """
        ...
```

### 3.2 Domain Models

```python
from pydantic import BaseModel, Field
from enum import Enum
from typing import List, Optional

class BiasType(str, Enum):
    GENDER = "gender"
    AGE = "age"
    ABILITY = "ability"

class BiasSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class BiasFlag(BaseModel):
    """A single instance of detected bias."""
    bias_type: BiasType
    severity: BiasSeverity
    phrase: str                    # The flagged text
    position: tuple[int, int]      # Start/end position in text
    explanation: str               # Why this is biased
    suggestion: Optional[str]      # Neutral alternative

class DetectorResult(BaseModel):
    """Result from a single detector."""
    detector_type: str
    flags: List[BiasFlag]
    confidence: float = Field(ge=0.0, le=1.0)

class AnalysisResult(BaseModel):
    """Complete analysis result."""
    text_hash: str                 # SHA256 of input (for deduplication)
    overall_score: int = Field(ge=0, le=100)  # 100 = no bias
    detector_results: List[DetectorResult]
    summary: str
    timestamp: str                 # ISO 8601
```

## 4. Data Flow

### 4.1 Analysis Request Flow

```
1. User submits job description text
   │
   ▼
2. API validates input (Pydantic schema)
   │
   ▼
3. BiasAnalyzer.analyze(text) called
   │
   ├──► GenderBiasDetector.detect(text) ──┐
   ├──► AgeBiasDetector.detect(text) ─────┼──► Aggregate DetectorResults
   └──► AbilityBiasDetector.detect(text) ─┘
                                          │
                                          ▼
4. Scorer calculates overall_score from flags
   │
   ▼
5. SuggestionGenerator adds alternatives
   │
   ▼
6. Return AnalysisResult to API
   │
   ▼
7. API returns JSON response
```

### 4.2 Scoring Algorithm

```
Base Score: 100 (perfect)

Deductions per flag:
- HIGH severity:   -15 points
- MEDIUM severity: -8 points
- LOW severity:    -3 points

Minimum score: 0
No bias detected: 100
```

## 5. Technology Stack

| Layer | Technology | Justification |
|-------|------------|---------------|
| Web Framework | FastAPI | Async, auto OpenAPI docs, Pydantic native |
| Validation | Pydantic v2 | Type safety, serialization, per STANDARDS.md |
| Bias Detection | Custom + word lists | No ML training needed, transparent logic |
| PDF Generation | ReportLab / WeasyPrint | Industry standard, no external API |
| Testing | pytest + pytest-cov | Coverage reporting, fixtures |
| Linting | ruff + mypy | Per STANDARDS.md |
| Deployment | Docker + Uvicorn | Single container, easy scaling |

## 6. Bias Detection Strategy

### 6.1 Gender Bias Detection

**Approach**: Word-list based + contextual patterns

**Word Lists** (based on academic research - Gaucher et al. 2011):
- Masculine-coded: "competitive", "dominant", "leader", "ninja", "rockstar"
- Feminine-coded: "supportive", "nurturing", "collaborative" (only flag if overused)

**Patterns**:
- Gendered pronouns: "he/his" in job requirements
- Gendered titles: "salesman", "chairman"

### 6.2 Age Bias Detection

**Flagged Terms**:
- Direct: "young", "energetic", "digital native", "recent graduate"
- Proxy: "0-2 years experience" (can exclude older career changers)
- Cultural: "beer pong Fridays", "ping pong table"

### 6.3 Ability Bias Detection

**Flagged Terms**:
- Physical assumptions: "must be able to lift", "stand for long periods"
- Ableist language: "crazy hours", "insane deadlines"
- Sensory assumptions: "must have valid driver's license" (when not essential)

## 7. API Specification (MVP)

### POST /api/v1/analyze

**Request:**
```json
{
  "text": "We are looking for a rockstar developer...",
  "include_suggestions": true
}
```

**Response:**
```json
{
  "overall_score": 72,
  "summary": "3 bias indicators detected",
  "flags": [
    {
      "bias_type": "gender",
      "severity": "medium",
      "phrase": "rockstar",
      "position": [25, 33],
      "explanation": "Masculine-coded term that may discourage female applicants",
      "suggestion": "skilled developer"
    }
  ],
  "timestamp": "2026-01-21T10:30:00Z"
}
```

### GET /api/v1/health

**Response:** `{"status": "healthy"}`

## 8. Security Considerations

1. **No data persistence**: Text analyzed in-memory only, not logged or stored
2. **Input validation**: Max text length 50,000 chars, sanitize HTML
3. **Rate limiting**: 10 requests/minute for free tier (future)
4. **API keys**: Required for Pro/Team tiers (future)

## 9. Implementation Phases

### Phase 1 (Current Sprint)
- [ ] Core domain models
- [ ] GenderBiasDetector with word lists
- [ ] Scorer logic
- [ ] Unit tests (100% coverage for core)

### Phase 2
- [ ] AgeBiasDetector
- [ ] AbilityBiasDetector
- [ ] FastAPI endpoints

### Phase 3
- [ ] PDF report generation
- [ ] HTML report generation
- [ ] Integration tests

## 10. Open Questions / Decisions

| Question | Decision | Rationale |
|----------|----------|-----------|
| Use BERT for context? | No (MVP) | Complexity vs. accuracy trade-off; word-lists sufficient for MVP |
| Support non-English? | No (MVP) | English-only per SPEC.md |
| Store analysis history? | No (MVP) | Privacy-first, no database needed |

---

**Document Version**: 1.0
**Last Updated**: 2026-01-21
**Author**: AI Architect Agent
