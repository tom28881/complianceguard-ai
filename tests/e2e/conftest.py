"""Pytest fixtures for E2E tests using Playwright."""

import subprocess
import time
import urllib.error
import urllib.request
from collections.abc import Generator

import pytest
from playwright.sync_api import Browser, Page, Playwright, sync_playwright


@pytest.fixture(scope="session")
def server_port() -> int:
    """Return the port for the test server."""
    return 8765


@pytest.fixture(scope="session")
def server_url(server_port: int) -> str:
    """Return the base URL for the test server."""
    return f"http://localhost:{server_port}"


@pytest.fixture(scope="session")
def live_server(server_port: int) -> Generator[subprocess.Popen[bytes], None, None]:
    """Start FastAPI server for E2E tests.

    Yields:
        Popen object representing the running server process.
    """
    process = subprocess.Popen(
        [
            "uvicorn",
            "src.adapters.api.app:create_app",
            "--factory",
            "--host",
            "127.0.0.1",
            "--port",
            str(server_port),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    # Wait for server to start with health check
    max_retries = 30
    for i in range(max_retries):
        time.sleep(0.5)
        if process.poll() is not None:
            stdout, stderr = process.communicate()
            raise RuntimeError(
                f"Server failed to start: {stderr.decode()}\n{stdout.decode()}"
            )
        try:
            response = urllib.request.urlopen(
                f"http://127.0.0.1:{server_port}/health", timeout=1
            )
            if response.status == 200:
                print(f"Server ready after {i+1} retries")
                break
        except (urllib.error.URLError, TimeoutError):
            continue
    else:
        process.terminate()
        raise RuntimeError("Server did not become ready in time")

    yield process

    # Cleanup
    process.terminate()
    process.wait(timeout=5)


@pytest.fixture(scope="session")
def playwright_instance() -> Generator[Playwright, None, None]:
    """Create Playwright instance for the test session.

    Yields:
        Playwright instance.
    """
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright) -> Generator[Browser, None, None]:
    """Launch browser for E2E tests.

    Yields:
        Browser instance.
    """
    browser = playwright_instance.chromium.launch(headless=True)
    yield browser
    browser.close()


@pytest.fixture
def page(
    browser: Browser, live_server: subprocess.Popen[bytes], server_url: str
) -> Generator[Page, None, None]:
    """Create a new browser page for each test.

    Args:
        browser: Browser instance.
        live_server: Running server process (ensures server is up).
        server_url: Base URL of the test server.

    Yields:
        Page instance.
    """
    context = browser.new_context()
    page = context.new_page()

    # Add console message logging for debugging
    page.on("console", lambda msg: print(f"[BROWSER CONSOLE] {msg.type}: {msg.text}"))
    page.on("pageerror", lambda err: print(f"[BROWSER ERROR] {err}"))
    page.on(
        "requestfailed",
        lambda request: print(f"[REQUEST FAILED] {request.url}: {request.failure}"),
    )

    page.goto(server_url)
    yield page
    context.close()
