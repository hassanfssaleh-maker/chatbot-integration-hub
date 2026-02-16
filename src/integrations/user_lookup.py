"""Mock user directory lookup integration.

Simulates looking up customer profiles in an enterprise directory,
a common need in chatbot flows where responses depend on the caller's context.
"""

from typing import Any

from src.integrations.base import BaseIntegration
from src.logger import get_logger, log_event

logger = get_logger(__name__)

# Mock user directory
_USER_DIRECTORY: dict[str, dict[str, Any]] = {
    "USR001": {
        "user_id": "USR001",
        "name": "Kari Nordmann",
        "email": "kari.nordmann@example.com",
        "department": "Personal Banking",
        "active_tickets": ["INC0012345"],
        "account_type": "premium",
    },
    "USR002": {
        "user_id": "USR002",
        "name": "Ola Hansen",
        "email": "ola.hansen@example.com",
        "department": "Corporate Banking",
        "active_tickets": [],
        "account_type": "standard",
    },
    "USR003": {
        "user_id": "USR003",
        "name": "Ingrid Berg",
        "email": "ingrid.berg@example.com",
        "department": "Insurance",
        "active_tickets": ["INC0012346"],
        "account_type": "premium",
    },
}


class UserLookupIntegration(BaseIntegration):
    """Looks up user information from the customer directory."""

    name: str = "user_lookup"

    async def execute(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Retrieve user profile by user_id.

        Args:
            payload: Must contain 'user_id'.

        Returns:
            User profile data or an error if the user is not found.
        """
        try:
            user_id = payload.get("user_id", "")
            if not user_id:
                return self.handle_error(
                    ValueError("user_id is required for user lookup"),
                    context=payload,
                )

            user = _USER_DIRECTORY.get(user_id)
            if not user:
                log_event(logger, "User not found", user_id=user_id)
                return {
                    "status": "error",
                    "data": None,
                    "error_message": f"User {user_id} not found in directory",
                }

            log_event(logger, "User lookup successful", user_id=user_id)
            return {"status": "success", "data": user}
        except Exception as exc:
            return self.handle_error(exc, context=payload)
