"""Root-level pytest fixtures for the EmailAI project."""

import pytest
import os


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Set up test environment variables for the entire test session."""
    os.environ["GROQ_API_KEY"] = "test_groq_api_key_for_unit_testing"
    os.environ["FLASK_DEBUG"] = "False"
    os.environ["ENVIRONMENT"] = "testing"
    yield
    os.environ.pop("GROQ_API_KEY", None)
    os.environ.pop("FLASK_DEBUG", None)
    os.environ.pop("ENVIRONMENT", None)
