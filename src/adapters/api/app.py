"""FastAPI application factory for ComplianceGuard AI."""

import logging
from collections.abc import Callable
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from src.adapters.api.routes import router
from src.config import get_settings

logger = logging.getLogger(__name__)

STATIC_DIR = Path(__file__).parent / "static"


def create_app() -> FastAPI:
    """Create and configure FastAPI application.

    Returns:
        Configured FastAPI application instance.
    """
    settings = get_settings()

    app = FastAPI(
        title="ComplianceGuard AI",
        description=(
            "AI-powered compliance scanner for business documents. "
            "Analyzes text for GDPR, AI Act, and privacy compliance issues."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # Add CORS middleware for development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    app.include_router(router)

    # Mount static files if directory exists
    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

        @app.get("/", include_in_schema=False)
        async def serve_frontend() -> FileResponse:
            """Serve the frontend HTML page."""
            return FileResponse(STATIC_DIR / "index.html")

    logger.info(
        "ComplianceGuard AI API initialized (host=%s, port=%d)",
        settings.api_host,
        settings.api_port,
    )

    return app


def get_app_factory() -> Callable[[], FastAPI]:
    """Return app factory for ASGI servers.

    Returns:
        Callable that creates FastAPI app.
    """
    return create_app
