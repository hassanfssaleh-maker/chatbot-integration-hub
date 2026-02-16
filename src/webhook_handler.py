"""FastAPI application that exposes the /webhook endpoint for chatbot platforms."""

from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.intent_router import IntentRouter
from src.logger import get_logger, log_event

logger = get_logger(__name__)

app = FastAPI(
    title="Chatbot Integration Hub",
    description=(
        "Receives webhook payloads from a chatbot platform, routes them to "
        "the correct integration (ticket system, knowledge base, user lookup), "
        "and returns a standardised response."
    ),
    version="1.0.0",
)

router = IntentRouter()


# --- Pydantic models ---

class WebhookPayload(BaseModel):
    """Incoming payload from the chatbot platform."""

    user_id: str = Field(..., min_length=1, description="Unique user identifier")
    message: str = Field(..., min_length=1, description="The user's message text")
    intent: str = Field(..., min_length=1, description="Classified intent from the chatbot NLU")
    session_id: str = Field(..., min_length=1, description="Conversation session identifier")
    metadata: dict[str, Any] | None = Field(
        default=None,
        description="Optional extra data (ticket_id, priority, etc.)",
    )


class HealthResponse(BaseModel):
    """Response model for the health check endpoint."""

    status: str
    version: str


# --- Endpoints ---

@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check() -> HealthResponse:
    """Health check endpoint for monitoring and load balancers."""
    return HealthResponse(status="healthy", version="1.0.0")


@app.post("/webhook", tags=["Webhook"])
async def handle_webhook(payload: WebhookPayload) -> dict[str, Any]:
    """Receive a chatbot platform webhook and return the integration response.

    The payload is validated by Pydantic, routed to the correct integration
    via the IntentRouter, and the result is returned in the standard
    chatbot-platform response format.
    """
    log_event(
        logger,
        "Webhook received",
        user_id=payload.user_id,
        intent=payload.intent,
        session_id=payload.session_id,
    )

    try:
        result = await router.route(payload.model_dump())
        log_event(
            logger,
            "Webhook processed",
            intent=payload.intent,
            status=result.get("status"),
        )
        return result
    except Exception as exc:
        log_event(logger, "Webhook processing failed", error=str(exc))
        raise HTTPException(status_code=500, detail="Internal processing error") from exc
