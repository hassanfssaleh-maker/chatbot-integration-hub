"""Tests for the webhook handler endpoint."""

import pytest
from fastapi.testclient import TestClient

from src.webhook_handler import app

client = TestClient(app)


def _valid_payload(**overrides):
    base = {
        "user_id": "USR001",
        "message": "I need help with my account",
        "intent": "search_knowledge",
        "session_id": "sess-abc-123",
        "metadata": None,
    }
    base.update(overrides)
    return base


class TestWebhookEndpoint:
    """Tests for POST /webhook."""

    def test_valid_payload_returns_200(self):
        response = client.post("/webhook", json=_valid_payload())
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "success"
        assert "response_text" in body

    def test_missing_user_id_returns_422(self):
        payload = _valid_payload()
        del payload["user_id"]
        response = client.post("/webhook", json=payload)
        assert response.status_code == 422

    def test_empty_message_returns_422(self):
        response = client.post("/webhook", json=_valid_payload(message=""))
        assert response.status_code == 422

    def test_missing_intent_returns_422(self):
        payload = _valid_payload()
        del payload["intent"]
        response = client.post("/webhook", json=payload)
        assert response.status_code == 422


class TestHealthEndpoint:
    """Tests for GET /health."""

    def test_health_returns_200(self):
        response = client.get("/health")
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "healthy"
        assert "version" in body
