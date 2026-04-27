"""Pytest fixtures for shared test resources."""

import pytest
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture(autouse=True)
def setup_env(monkeypatch):
    """Set up environment variables for each test."""
    monkeypatch.setenv("GROQ_API_KEY", "test_groq_api_key_for_unit_testing")
    monkeypatch.setenv("FLASK_DEBUG", "False")
    monkeypatch.setenv("ENVIRONMENT", "testing")


@pytest.fixture(scope="session")
def test_groq_api_key():
    """Provide a test Groq API key."""
    return "test_groq_api_key_for_unit_testing"


@pytest.fixture(scope="session")
def test_app():
    """Create a Flask app instance for testing."""
    from app import create_app
    app = create_app()
    app.config["TESTING"] = True
    app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
    return app


@pytest.fixture
def client(test_app):
    """Provide a test client for the Flask app."""
    with test_app.test_client() as client:
        yield client
