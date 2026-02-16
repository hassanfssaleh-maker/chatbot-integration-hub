"""Abstract base class for all integrations."""

from abc import ABC, abstractmethod
from typing import Any

from src.logger import get_logger, log_event

logger = get_logger(__name__)


class BaseIntegration(ABC):
    """Base class that all integrations must inherit from.

    Provides a common interface for executing integration calls,
    validating responses, and handling errors consistently.
    """

    name: str = "base"

    @abstractmethod
    async def execute(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Execute the integration call.

        Args:
            payload: The validated webhook payload data.

        Returns:
            Raw result from the integration.
        """

    def validate_response(self, response: dict[str, Any]) -> bool:
        """Validate that the integration response has the expected structure.

        Args:
            response: The raw response from the integration.

        Returns:
            True if valid, False otherwise.
        """
        required_keys = {"status", "data"}
        return required_keys.issubset(response.keys())

    def handle_error(self, error: Exception, context: dict[str, Any] | None = None) -> dict[str, Any]:
        """Produce a standardised error response and log the failure.

        Args:
            error: The exception that occurred.
            context: Optional context about the failed operation.

        Returns:
            Error response dictionary.
        """
        log_event(
            logger,
            f"Integration error in {self.name}",
            error=str(error),
            context=context,
        )
        return {
            "status": "error",
            "data": None,
            "error_message": str(error),
            "integration": self.name,
        }
