# SPEC.md - ComplianceGuard AI

## Product Vision
**ComplianceGuard AI** is a B2B SaaS tool that helps small and medium businesses (SMBs) ensure their documents, emails, and policies comply with AI disclosure requirements and data privacy regulations.

---

## Problem Statement
- **65%** of SMB owners worry about patchwork state AI/privacy laws hindering growth
- **Only 31%** feel prepared for disclosure requirements and risk assessments
- **95%** anticipate compliance hurdles in 2026
- Enterprise compliance tools cost $500-5000/mo - unaffordable for SMBs

---

## Solution
A simple, affordable compliance scanner that:
1. Analyzes text documents for compliance gaps
2. Detects missing AI disclosure notices
3. Identifies data consent language issues
4. Flags privacy policy violations
5. Generates actionable compliance reports

---

## Target Market

### Primary Segment
- **SMBs** (1-50 employees) in US and EU
- Industries: SaaS, E-commerce, Consulting, Healthcare, Finance
- Decision makers: Founders, COOs, Legal/Compliance leads

### Pain Points
1. Fear of regulatory fines (GDPR: up to 4% revenue, state AI laws: $2,500-7,500/violation)
2. No in-house legal expertise
3. Existing tools too complex or expensive

---

## Core Features (MVP)

### 1. Document Compliance Scanner
- **Input**: Text (paste), file upload (.txt, .pdf, .docx)
- **Output**: Compliance report with:
  - Overall compliance score (0-100%)
  - Detected issues by category
  - Specific text flagged
  - Remediation suggestions

### 2. Compliance Categories
| Category | What We Detect |
|----------|----------------|
| **AI Disclosure** | Missing AI usage disclosure, automated decision notices |
| **Data Consent** | Missing consent language, opt-out mechanisms |
| **Privacy Policy** | Missing required sections (data collection, retention, rights) |
| **Cookie Compliance** | Missing cookie notice, consent mechanisms |
| **GDPR Indicators** | EU-specific requirements (DPO contact, cross-border transfers) |

### 3. Report Generation
- PDF compliance report with:
  - Executive summary
  - Issue breakdown by severity (Critical/High/Medium/Low)
  - Specific text excerpts with context
  - Recommended fixes with templates

---

## Technical Approach

### Detection Method
- **Rule-based** (no ML required)
- Regex patterns for required phrases
- Word-list matching for compliance terms
- Section detection for policy structure

### Architecture (Hexagonal)
```
src/
├── core/
│   ├── models.py          # Domain models
│   ├── detectors/         # Compliance detectors (Protocol pattern)
│   │   ├── ai_disclosure.py
│   │   ├── data_consent.py
│   │   ├── privacy_policy.py
│   │   ├── cookie_compliance.py
│   │   └── gdpr.py
│   ├── analyzer.py        # Orchestrator
│   └── scorer.py          # Score calculator
├── adapters/
│   ├── api/               # FastAPI endpoints
│   └── reports/           # PDF generation
└── data/
    └── compliance_rules/  # JSON rule definitions
```

### Tech Stack
- **Backend**: Python 3.11+, FastAPI
- **PDF**: ReportLab
- **Testing**: pytest, Playwright (E2E)
- **Deployment**: Docker, Render

---

## API Endpoints

### POST /analyze
```json
// Request
{
  "text": "Our website uses cookies...",
  "document_type": "privacy_policy"  // optional
}

// Response
{
  "score": 72,
  "grade": "C",
  "issues": [
    {
      "category": "cookie_compliance",
      "severity": "high",
      "issue": "Missing cookie consent mechanism",
      "text_match": "Our website uses cookies",
      "suggestion": "Add: 'By continuing to use this site, you consent to our use of cookies. You can manage your preferences at [link].'"
    }
  ],
  "summary": {
    "critical": 0,
    "high": 2,
    "medium": 3,
    "low": 1
  }
}
```

### POST /analyze/pdf
Same input, returns PDF report

### GET /health
Health check endpoint

---

## Pricing Model

| Tier | Price | Features |
|------|-------|----------|
| **Free** | $0 | 5 scans/month, basic report |
| **Pro** | $19/mo | Unlimited scans, PDF reports, templates |
| **Business** | $49/mo | Team access, API, priority support |

---

## Success Metrics
- **Week 1**: MVP deployed, 10 beta users
- **Month 1**: 100 free users, 10 paid conversions
- **Month 3**: $1,000 MRR

---

## Out of Scope (v1)
- Real-time monitoring
- Integration with document management systems
- Multi-language support (English only for MVP)
- Legal advice (tool provides guidance, not legal opinion)

---

## Competitive Advantage
1. **Price**: $19/mo vs $500+/mo enterprise tools
2. **Simplicity**: No setup, paste text and get results
3. **Speed**: Results in <5 seconds
4. **Actionable**: Provides specific fix templates, not just flags

---

## Risk Mitigation
- **Legal disclaimer**: Tool provides compliance guidance, not legal advice
- **False positives**: Conservative detection with manual override
- **Regulation changes**: JSON-based rules allow rapid updates
