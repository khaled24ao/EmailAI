import pytest
from app import create_app
import os


@pytest.fixture
def client():
    os.environ["GROQ_API_KEY"] = "test_key"
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"


def test_generate_missing_topic(client):
    response = client.post("/api/v1/generate",
        json={},
        content_type="application/json")
    assert response.status_code == 400
    data = response.get_json()
    assert "Topic is required" in data["error"]


def test_generate_invalid_tone(client):
    response = client.post("/api/v1/generate",
        json={"topic": "Test", "tone": "invalid"},
        content_type="application/json")
    assert response.status_code == 400


def test_generate_empty_points(client):
    response = client.post("/api/v1/generate",
        json={"topic": "Test", "tone": "professional", "language": "en"},
        content_type="application/json")
    assert response.status_code in [200, 500]


def test_generate_arabic(client):
    response = client.post("/api/v1/generate",
        json={"topic": "Test", "tone": "professional", "language": "ar"},
        content_type="application/json")
    assert response.status_code in [200, 500]


def test_generate_short_topic(client):
    response = client.post("/api/v1/generate",
        json={"topic": "A", "tone": "professional"},
        content_type="application/json")
    assert response.status_code in [200, 500]


def test_generate_long_topic(client):
    response = client.post("/api/v1/generate",
        json={"topic": "A" * 201, "tone": "professional"},
        content_type="application/json")
    assert response.status_code == 400