"""Mock ServiceNow ticket system integration.

Modelled after real ServiceNow REST API patterns used at DNB.
In production, the mock data would be replaced with actual HTTP calls
to the ServiceNow Table API.
"""

import uuid
from datetime import datetime, timezone
from typing import Any

from src.integrations.base import BaseIntegration
from src.logger import get_logger, log_event

logger = get_logger(__name__)

# In-memory store simulating the ServiceNow incidents table
_TICKET_STORE: dict[str, dict[str, Any]] = {
    "INC0012345": {
        "ticket_id": "INC0012345",
        "title": "Unable to access online banking",
        "description": "Customer reports 403 error when logging in.",
        "priority": "high",
        "status": "in_progress",
        "assigned_to": "IT Support L2",
        "created_at": "2026-02-14T09:30:00Z",
        "updated_at": "2026-02-15T11:00:00Z",
    },
    "INC0012346": {
        "ticket_id": "INC0012346",
        "title": "Credit card statement not loading",
        "description": "PDF statement returns blank page.",
        "priority": "medium",
        "status": "open",
        "assigned_to": "IT Support L1",
        "created_at": "2026-02-15T14:00:00Z",
        "updated_at": "2026-02-15T14:00:00Z",
    },
}


class TicketSystemIntegration(BaseIntegration):
    """Integration with a ServiceNow-style ticket system.

    Supports creating new incidents and checking the status of existing ones.
    """

    name: str = "ticket_system"

    async def execute(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Route to create or status-check based on the original intent.

        Args:
            payload: Must contain 'intent' and relevant fields.

        Returns:
            Integration result with status and data.
        """
        intent = payload.get("intent", "")
        try:
            if intent == "create_ticket":
                return await self.create_ticket(payload)
            elif intent == "check_ticket_status":
                return await self.get_ticket_status(payload)
            else:
                return self.handle_error(
                    ValueError(f"Unsupported ticket intent: {intent}"),
                    context={"intent": intent},
                )
        except Exception as exc:
            return self.handle_error(exc, context=payload)

    async def create_ticket(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Create a new incident ticket.

        Args:
            payload: Should contain 'message' with ticket details.
                     Optionally 'metadata' with 'priority' and 'title'.

        Returns:
            Result containing the new ticket ID and details.
        """
        metadata = payload.get("metadata") or {}
        title = metadata.get("title", payload.get("message", "New support request"))
        description = payload.get("message", "")
        priority = metadata.get("priority", "medium")

        ticket_id = f"INC{uuid.uuid4().hex[:7].upper()}"
        now = datetime.now(timezone.utc).isoformat()

        ticket = {
            "ticket_id": ticket_id,
            "title": title,
            "description": description,
            "priority": priority,
            "status": "open",
            "assigned_to": "IT Support L1",
            "created_at": now,
            "updated_at": now,
        }
        _TICKET_STORE[ticket_id] = ticket

        log_event(logger, "Ticket created", ticket_id=ticket_id, priority=priority)

        return {"status": "success", "data": ticket}

    async def get_ticket_status(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Look up the status of an existing ticket.

        Args:
            payload: Should contain 'metadata.ticket_id' or the ID in the message.

        Returns:
            Result with ticket details or an error if not found.
        """
        metadata = payload.get("metadata") or {}
        ticket_id = metadata.get("ticket_id", "")

        if not ticket_id:
            # Try to extract from message text (e.g. "Status of INC0012345")
            message = payload.get("message", "")
            for word in message.split():
                if word.upper().startswith("INC"):
                    ticket_id = word.upper()
                    break

        ticket = _TICKET_STORE.get(ticket_id)
        if not ticket:
            log_event(logger, "Ticket not found", ticket_id=ticket_id)
            return {
                "status": "error",
                "data": None,
                "error_message": f"Ticket {ticket_id} not found",
            }

        log_event(logger, "Ticket status retrieved", ticket_id=ticket_id)
        return {"status": "success", "data": ticket}
