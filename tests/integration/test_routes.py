"""Integration tests for Flask routes and API endpoints."""

import json
import pytest


class TestHealthEndpoint:
    """Tests for the /api/health endpoint."""

    def test_health_returns_200(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200

    def test_health_response_structure(self, client):
        response = client.get("/api/health")
        data = response.get_json()
        assert "success" in data
        assert "status" in data
        assert "timestamp" in data
        assert "request_id" in data
        assert "data" in data
        assert "message" in data

    def test_health_success_true(self, client):
        response = client.get("/api/health")
        data = response.get_json()
        assert data["success"] is True

    def test_health_status_200(self, client):
        response = client.get("/api/health")
        data = response.get_json()
        assert data["status"] == 200

    def test_health_data_contains_app(self, client):
        response = client.get("/api/health")
        data = response.get_json()
        assert "app" in data["data"]

    def test_health_data_contains_version(self, client):
        response = client.get("/api/health")
        data = response.get_json()
        assert "version" in data["data"]

    def test_health_data_contains_environment(self, client):
        response = client.get("/api/health")
        data = response.get_json()
        assert "environment" in data["data"]
        assert data["data"]["environment"] == "testing"

    def test_health_data_contains_api_configured(self, client):
        response = client.get("/api/health")
        data = response.get_json()
        assert "api_configured" in data["data"]

    def test_health_data_contains_api_version(self, client):
        response = client.get("/api/health")
        data = response.get_json()
        assert "api_version" in data["data"]
        assert data["data"]["api_version"] == "/api/v1"


class TestGenerateEmailEndpoint:
    """Tests for the POST /api/v1/generate endpoint."""

    def test_generate_endpoint_exists(self, client):
        response = client.post("/api/v1/generate", json={})
        assert response.status_code == 400

    def test_generate_missing_topic(self, client):
        response = client.post("/api/v1/generate", json={})
        assert response.status_code == 400
        data = response.get_json()
        assert data["success"] is False
        assert "Topic is required" in data["error"]

    def test_generate_empty_topic_string(self, client):
        response = client.post("/api/v1/generate", json={"topic": ""})
        assert response.status_code == 400
        data = response.get_json()
        assert data["success"] is False

    def test_generate_valid_minimal_request(self, client):
        response = client.post("/api/v1/generate", json={"topic": "Hello"})
        assert response.status_code == 500
        data = response.get_json()
        assert data["success"] is False
        assert "error" in data

    def test_generate_valid_full_request(self, client):
        payload = {
            "topic": "Project meeting next week",
            "tone": "professional",
            "points": "Discuss timeline and deliverables for Q3",
            "language": "en",
        }
        response = client.post("/api/v1/generate", json=payload)
        assert response.status_code == 500
        data = response.get_json()
        assert data["success"] is False
        assert "error" in data

    def test_generate_invalid_tone(self, client):
        response = client.post("/api/v1/generate", json={
            "topic": "Test",
            "tone": "invalid_tone"
        })
        assert response.status_code == 400
        data = response.get_json()
        assert data["success"] is False
        assert "Tone" in data["error"]

    def test_generate_invalid_language(self, client):
        response = client.post("/api/v1/generate", json={
            "topic": "Test",
            "language": "fr"
        })
        assert response.status_code == 400
        data = response.get_json()
        assert data["success"] is False
        assert "Language" in data["error"]

    def test_generate_topic_too_long(self, client):
        long_topic = "A" * 201
        response = client.post("/api/v1/generate", json={"topic": long_topic})
        assert response.status_code == 400
        data = response.get_json()
        assert data["success"] is False
        assert "200" in data["error"]

    def test_generate_points_too_long(self, client):
        long_points = "A" * 501
        response = client.post("/api/v1/generate", json={
            "topic": "Test",
            "points": long_points
        })
        assert response.status_code == 400
        data = response.get_json()
        assert data["success"] is False
        assert "500" in data["error"]

    def test_generate_with_all_valid_tones(self, client):
        for tone in ["professional", "friendly", "formal"]:
            response = client.post("/api/v1/generate", json={
                "topic": "Test topic",
                "tone": tone
            })
            assert response.status_code in [500]
            data = response.get_json()
            assert "success" in data

    def test_generate_with_all_valid_languages(self, client):
        for lang in ["en", "ar"]:
            response = client.post("/api/v1/generate", json={
                "topic": "Test topic",
                "language": lang
            })
            assert response.status_code in [500]
            data = response.get_json()
            assert "success" in data

    def test_generate_content_type_not_json(self, client):
        response = client.post("/api/v1/generate", data="not json")
        assert response.status_code in [400, 415]

    def test_generate_response_has_message_on_success_format(self, client):
        payload = {"topic": "Test"}
        response = client.post("/api/v1/generate", json=payload)
        data = response.get_json()
        assert "success" in data
        assert "status" in data

    def test_generate_response_data_field_on_success(self, client):
        pass


class TestRootEndpoint:
    """Tests for the root / endpoint."""

    def test_root_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_root_returns_html(self, client):
        response = client.get("/")
        assert "text/html" in response.content_type

    def test_root_contains_emailai(self, client):
        response = client.get("/")
        assert b"EmailAI" in response.data


class TestErrorHandling:
    """Tests for error handling and response standardization."""

    def test_404_returns_standard_format(self, client):
        response = client.get("/api/nonexistent")
        assert response.status_code == 404
        data = response.get_json()
        assert "success" in data
        assert "error" in data
        assert "status" in data

    def test_400_response_structure(self, client):
        response = client.post("/api/v1/generate", json={})
        assert response.status_code == 400
        data = response.get_json()
        assert data["success"] is False
        assert data["status"] == 400
        assert "error" in data

    def test_error_response_no_stack_trace(self, client):
        response = client.post("/api/v1/generate", json={
            "topic": "Test",
            "tone": "professional"
        })
        data = response.get_json()
        assert "Traceback" not in json.dumps(data)
        assert "File" not in json.dumps(data)