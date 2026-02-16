"""Tests for the intent router."""

import pytest

from src.intent_router import IntentRouter

router = IntentRouter()


def _payload(intent: str = "fallback", message: str = "test", **extra):
    base = {
        "user_id": "USR001",
        "message": message,
        "intent": intent,
        "session_id": "sess-test",
        "metadata": None,
    }
    base.update(extra)
    return base


class TestIntentRouter:
    """Tests for IntentRouter.route()."""

    @pytest.mark.asyncio
    async def test_routes_to_ticket_creation(self):
        result = await router.route(_payload(intent="create_ticket", message="Laptop is broken"))
        assert result["status"] == "success"
        assert "ticket" in result["response_text"].lower()

    @pytest.mark.asyncio
    async def test_routes_to_knowledge_search(self):
        result = await router.route(_payload(intent="search_knowledge", message="How to reset password"))
        assert result["status"] == "success"
        assert "article" in result["response_text"].lower() or "found" in result["response_text"].lower()

    @pytest.mark.asyncio
    async def test_fallback_for_unknown_intent(self):
        result = await router.route(_payload(intent="unknown_intent_xyz"))
        assert result["status"] == "success"
        assert "not sure" in result["response_text"].lower() or "rephrase" in result["response_text"].lower()

    @pytest.mark.asyncio
    async def test_routes_to_user_lookup(self):
        result = await router.route(_payload(intent="lookup_user", user_id="USR001"))
        assert result["status"] == "success"
        assert "Kari Nordmann" in result["response_text"]

    @pytest.mark.asyncio
    async def test_user_lookup_not_found(self):
        result = await router.route(_payload(intent="lookup_user", user_id="NONEXISTENT"))
        assert result["status"] == "error"
