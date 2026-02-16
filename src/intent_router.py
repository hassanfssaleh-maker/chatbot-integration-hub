"""Routes incoming messages to the correct integration based on intent."""

from typing import Any

from src.integrations.ticket_system import TicketSystemIntegration
from src.integrations.knowledge_base import KnowledgeBaseIntegration
from src.integrations.user_lookup import UserLookupIntegration
from src.response_formatter import ResponseFormatter
from src.logger import get_logger, log_event

logger = get_logger(__name__)

# Integration singletons
_ticket_system = TicketSystemIntegration()
_knowledge_base = KnowledgeBaseIntegration()
_user_lookup = UserLookupIntegration()

# Intent → integration mapping (O(1) lookup)
INTENT_MAP: dict[str, Any] = {
    "create_ticket": _ticket_system,
    "check_ticket_status": _ticket_system,
    "search_knowledge": _knowledge_base,
    "lookup_user": _user_lookup,
}

formatter = ResponseFormatter()


class IntentRouter:
    """Reads the intent field from a validated payload and delegates
    to the appropriate integration, then formats the response."""

    async def route(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Determine which integration to call and return a formatted response.

        Args:
            payload: Validated webhook payload with at least 'intent' and 'message'.

        Returns:
            Standardised response dict ready for the chatbot platform.
        """
        intent = payload.get("intent", "fallback")
        log_event(logger, "Routing intent", intent=intent, session_id=payload.get("session_id"))

        if intent == "fallback" or intent not in INTENT_MAP:
            return self._fallback_response(intent)

        integration = INTENT_MAP[intent]
        log_event(
            logger,
            "Dispatching to integration",
            integration=integration.name,
            intent=intent,
        )

        result = await integration.execute(payload)

        if result.get("status") == "error":
            return formatter.format_error(
                error_message=result.get("error_message", "Integration call failed"),
                metadata={"intent": intent, "integration": integration.name},
            )

        return self._format_integration_result(intent, result)

    def _fallback_response(self, intent: str) -> dict[str, Any]:
        """Return a friendly default response for unrecognised intents.

        Args:
            intent: The unrecognised intent string.

        Returns:
            Formatted fallback response.
        """
        log_event(logger, "Fallback triggered", intent=intent)
        return formatter.format_success(
            response_text=(
                "I'm not sure how to help with that. "
                "Could you rephrase your question, or would you like to speak to an agent?"
            ),
            metadata={"original_intent": intent},
            suggested_actions=["Rephrase question", "Talk to agent", "Go to main menu"],
        )

    def _format_integration_result(self, intent: str, result: dict[str, Any]) -> dict[str, Any]:
        """Convert raw integration data into a user-friendly response.

        Args:
            intent: The matched intent.
            result: Raw result from the integration.

        Returns:
            Formatted response dict.
        """
        data = result.get("data", {})

        if intent == "create_ticket":
            return formatter.format_success(
                response_text=(
                    f"Your support ticket has been created. "
                    f"Ticket ID: {data.get('ticket_id')}. "
                    f"Priority: {data.get('priority')}. "
                    f"Our team will get back to you shortly."
                ),
                metadata={"ticket_id": data.get("ticket_id"), "priority": data.get("priority")},
                suggested_actions=["Check ticket status", "Create another ticket"],
            )

        if intent == "check_ticket_status":
            return formatter.format_success(
                response_text=(
                    f"Ticket {data.get('ticket_id')} is currently "
                    f"'{data.get('status')}'. "
                    f"Assigned to: {data.get('assigned_to')}."
                ),
                metadata={
                    "ticket_id": data.get("ticket_id"),
                    "status": data.get("status"),
                    "assigned_to": data.get("assigned_to"),
                },
                suggested_actions=["Create new ticket", "Go to main menu"],
            )

        if intent == "search_knowledge":
            articles = data.get("articles", [])
            if not articles:
                return formatter.format_success(
                    response_text="I couldn't find any articles matching your question.",
                    metadata={"query": "search"},
                    suggested_actions=["Rephrase question", "Talk to agent"],
                )
            top = articles[0]
            return formatter.format_success(
                response_text=(
                    f"I found {data.get('total', 0)} article(s). "
                    f"Top result: **{top.get('title')}** — {top.get('content')}"
                ),
                metadata={"articles_found": data.get("total"), "top_article_id": top.get("id")},
                suggested_actions=["See more results", "Create support ticket"],
            )

        if intent == "lookup_user":
            return formatter.format_success(
                response_text=(
                    f"User found: {data.get('name')} "
                    f"({data.get('department')}). "
                    f"Account type: {data.get('account_type')}. "
                    f"Active tickets: {len(data.get('active_tickets', []))}."
                ),
                metadata={
                    "user_id": data.get("user_id"),
                    "department": data.get("department"),
                },
                suggested_actions=["View tickets", "Go to main menu"],
            )

        # Generic fallback for any new intent that hasn't been formatted yet
        return formatter.format_success(
            response_text="Request processed successfully.",
            metadata={"intent": intent, "raw_data": data},
        )
