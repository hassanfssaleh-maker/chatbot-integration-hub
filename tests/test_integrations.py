"""Tests for individual integration classes."""

import pytest

from src.integrations.ticket_system import TicketSystemIntegration
from src.integrations.knowledge_base import KnowledgeBaseIntegration
from src.integrations.user_lookup import UserLookupIntegration


class TestTicketSystem:
    """Tests for TicketSystemIntegration."""

    @pytest.mark.asyncio
    async def test_create_ticket_returns_ticket_id(self):
        integration = TicketSystemIntegration()
        result = await integration.execute({
            "intent": "create_ticket",
            "message": "My screen is broken",
            "metadata": {"priority": "high", "title": "Broken screen"},
        })
        assert result["status"] == "success"
        assert result["data"]["ticket_id"].startswith("INC")
        assert result["data"]["priority"] == "high"

    @pytest.mark.asyncio
    async def test_check_existing_ticket_status(self):
        integration = TicketSystemIntegration()
        result = await integration.execute({
            "intent": "check_ticket_status",
            "message": "",
            "metadata": {"ticket_id": "INC0012345"},
        })
        assert result["status"] == "success"
        assert result["data"]["status"] == "in_progress"

    @pytest.mark.asyncio
    async def test_check_nonexistent_ticket(self):
        integration = TicketSystemIntegration()
        result = await integration.execute({
            "intent": "check_ticket_status",
            "message": "",
            "metadata": {"ticket_id": "INC_FAKE"},
        })
        assert result["status"] == "error"

    @pytest.mark.asyncio
    async def test_extract_ticket_id_from_message(self):
        integration = TicketSystemIntegration()
        result = await integration.execute({
            "intent": "check_ticket_status",
            "message": "What is the status of INC0012345",
            "metadata": {},
        })
        assert result["status"] == "success"
        assert result["data"]["ticket_id"] == "INC0012345"


class TestKnowledgeBase:
    """Tests for KnowledgeBaseIntegration."""

    @pytest.mark.asyncio
    async def test_search_returns_results(self):
        integration = KnowledgeBaseIntegration()
        result = await integration.execute({
            "message": "How do I reset my password",
        })
        assert result["status"] == "success"
        assert result["data"]["total"] > 0
        assert "password" in result["data"]["articles"][0]["title"].lower()

    @pytest.mark.asyncio
    async def test_search_no_results(self):
        integration = KnowledgeBaseIntegration()
        result = await integration.execute({
            "message": "quantum physics entanglement",
        })
        assert result["status"] == "success"
        assert result["data"]["total"] == 0

    @pytest.mark.asyncio
    async def test_empty_query_returns_error(self):
        integration = KnowledgeBaseIntegration()
        result = await integration.execute({"message": ""})
        assert result["status"] == "error"


class TestUserLookup:
    """Tests for UserLookupIntegration."""

    @pytest.mark.asyncio
    async def test_lookup_existing_user(self):
        integration = UserLookupIntegration()
        result = await integration.execute({"user_id": "USR001"})
        assert result["status"] == "success"
        assert result["data"]["name"] == "Kari Nordmann"

    @pytest.mark.asyncio
    async def test_lookup_nonexistent_user(self):
        integration = UserLookupIntegration()
        result = await integration.execute({"user_id": "USR_FAKE"})
        assert result["status"] == "error"

    @pytest.mark.asyncio
    async def test_lookup_missing_user_id(self):
        integration = UserLookupIntegration()
        result = await integration.execute({})
        assert result["status"] == "error"
