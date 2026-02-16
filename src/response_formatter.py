"""Formats raw integration responses into the standard chatbot platform format."""

from typing import Any

from src.logger import get_logger, log_event

logger = get_logger(__name__)


class ResponseFormatter:
    """Transforms integration results into a consistent JSON structure
    expected by the chatbot platform."""

    @staticmethod
    def format_success(
        response_text: str,
        metadata: dict[str, Any] | None = None,
        suggested_actions: list[str] | None = None,
    ) -> dict[str, Any]:
        """Format a successful integration result.

        Args:
            response_text: Human-readable answer for the end user.
            metadata: Extra data from the integration (IDs, links, etc.).
            suggested_actions: Follow-up actions the user can take.

        Returns:
            Standardised response dictionary.
        """
        response = {
            "response_text": response_text,
            "metadata": metadata or {},
            "suggested_actions": suggested_actions or [],
            "status": "success",
        }
        log_event(logger, "Response formatted", status="success")
        return response

    @staticmethod
    def format_error(
        error_message: str,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Format an error into the standard response structure.

        Args:
            error_message: Description of what went wrong.
            metadata: Optional context about the error.

        Returns:
            Standardised error response dictionary.
        """
        response = {
            "response_text": error_message,
            "metadata": metadata or {},
            "suggested_actions": ["Contact support if this issue persists"],
            "status": "error",
        }
        log_event(logger, "Error response formatted", error=error_message)
        return response
