# ComplianceGuard AI - Production Dockerfile
# Multi-stage build for minimal image size and security

# Stage 1: Build dependencies
FROM python:3.12-slim AS builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy and install dependencies (production only)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    grep -v "^#" requirements.txt | grep -v "pytest" | grep -v "ruff" | grep -v "mypy" | grep -v "httpx" | grep -v "playwright" > requirements-prod.txt && \
    pip install --no-cache-dir -r requirements-prod.txt

# Stage 2: Production image
FROM python:3.12-slim AS production

# Security: Run as non-root user
RUN groupadd --gid 1000 cguser && \
    useradd --uid 1000 --gid cguser --shell /bin/bash --create-home cguser

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy application code
COPY --chown=cguser:cguser src/ ./src/
COPY --chown=cguser:cguser data/ ./data/

# Switch to non-root user
USER cguser

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    CG_API_HOST=0.0.0.0 \
    CG_API_PORT=8000 \
    CG_DATA_DIR=data \
    CG_RULES_DIR=data/compliance_rules

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Run application
# Note: Render sets $PORT env var, fallback to 8000 for local development
CMD uvicorn src.adapters.api.app:create_app --factory --host 0.0.0.0 --port ${PORT:-8000}
