# FairHire AI

AI-powered bias detection tool for job postings. Helps SMB recruiters identify and eliminate discriminatory language in job descriptions.

## Features

- **Gender Bias Detection**: Identifies masculine/feminine-coded language
- **Age Bias Detection**: Flags ageist terms and experience caps
- **Ability Bias Detection**: Detects ableist language and assumptions
- **Instant Scoring**: 0-100 bias score with detailed explanations
- **PDF Reports**: Downloadable audit reports for compliance
- **REST API**: Easy integration with existing ATS/HRIS systems

## Quick Start

### Local Development

```bash
# Clone and setup
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run tests
pytest

# Start development server
uvicorn src.adapters.api.app:create_app --factory --reload
```

### Docker

```bash
# Build and run
docker-compose up

# Or build manually
docker build -t fairhire-ai .
docker run -p 8000:8000 fairhire-ai
```

### API Usage

```bash
# Analyze job posting
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Looking for a young, aggressive salesperson"}'

# Health check
curl http://localhost:8000/health

# Download PDF report
curl -X POST http://localhost:8000/analyze/pdf \
  -H "Content-Type: application/json" \
  -d '{"text": "Your job posting text here"}' \
  --output report.pdf
```

## Deployment to Render

### Option 1: One-Click Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

### Option 2: Manual Setup

1. Push code to GitHub repository
2. Connect repository to Render Dashboard
3. Render auto-detects `render.yaml` blueprint
4. Deploy

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `FAIRHIRE_API_HOST` | `0.0.0.0` | API bind host |
| `FAIRHIRE_API_PORT` | `8000` | API port |
| `FAIRHIRE_MAX_TEXT_LENGTH` | `50000` | Max input characters |
| `FAIRHIRE_DATA_DIR` | `data` | Data directory path |

## Project Structure

```
src/
  core/           # Business logic (framework-agnostic)
    detectors/    # Bias detection algorithms
    models.py     # Domain models
    analyzer.py   # Orchestrator
    scorer.py     # Scoring logic
  adapters/       # Infrastructure
    api/          # FastAPI routes and schemas
    reports/      # PDF generation
data/
  wordlists/      # Bias term dictionaries
tests/
  unit/           # Unit tests (TDD)
  e2e/            # Playwright browser tests
```

## Quality Metrics

- **Test Coverage**: 93%
- **Total Tests**: 202 (178 unit + 24 E2E)
- **Type Safety**: Full mypy compliance
- **Linting**: ruff clean

## License

Proprietary - All rights reserved
