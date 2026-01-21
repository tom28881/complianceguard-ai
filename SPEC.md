# SPEC.md - FairHire AI: Bias Auditing Tool for SMB Recruitment

## Problem Statement

Small and medium businesses (SMBs) increasingly use AI tools for recruitment (resume screening, candidate scoring). However, these tools often contain hidden biases that can lead to:
- **Legal liability** - discrimination lawsuits under EEOC, EU AI Act
- **Reputational damage** - public backlash for biased hiring
- **Missed talent** - qualified candidates filtered out unfairly

Enterprise solutions exist (IBM, Microsoft) but cost $10,000+/year. SMBs have **no affordable option**.

## Solution: FairHire AI

A simple SaaS tool that:
1. **Analyzes** uploaded job descriptions for biased language
2. **Audits** resume screening criteria for demographic bias
3. **Generates** compliance reports for legal protection
4. **Suggests** fixes with concrete recommendations

## Target Customer

- **Primary**: SMBs with 10-200 employees using any ATS (Applicant Tracking System)
- **Secondary**: HR consultants serving multiple small clients
- **Geography**: US and EU (strongest regulatory pressure)

## Core Features (MVP)

### F1: Job Description Bias Scanner
- Upload job description text
- Detect gendered language, age bias, ability bias
- Score 0-100 with specific flagged phrases
- Suggest neutral alternatives

### F2: Resume Criteria Auditor
- Input screening criteria (e.g., "5+ years experience", "top university")
- Analyze for proxy discrimination patterns
- Flag criteria correlated with protected characteristics

### F3: Compliance Report Generator
- Generate PDF/HTML audit report
- Include timestamps for legal defensibility
- Summary of findings + remediation steps

## Technical Constraints

- **No ML training required** - use existing bias detection libraries
- **Privacy-first** - no data stored after analysis (or encrypted at rest)
- **Simple deployment** - single Docker container or serverless

## Monetization

| Tier | Price | Features |
|------|-------|----------|
| Free | $0 | 3 JD scans/month |
| Pro | $29/month | Unlimited scans, reports |
| Team | $79/month | Multi-user, API access |

## Success Metrics

- **Week 1**: Working MVP with F1
- **Week 2**: Add F2 + landing page
- **Week 4**: First paying customer
- **Month 3**: $1,000 MRR

## Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Accuracy of bias detection | Use established libraries (textstat, gender-guesser), cite academic sources |
| Legal claims about our tool | Clear disclaimers, "advisory only" positioning |
| Low conversion | Freemium model, content marketing on HR compliance |

## Out of Scope (v1)

- Full ATS integration
- Real-time API for automated pipelines
- Multi-language support (English only for MVP)
- Custom model training

## Next Steps

1. Create ARCHITECTURE.md with technical design
2. Set up project structure per STANDARDS.md
3. Implement F1 (Job Description Scanner) using TDD
