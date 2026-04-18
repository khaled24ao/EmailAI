import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

@pytest.fixture(autouse=True)
def setup_env(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test_key")