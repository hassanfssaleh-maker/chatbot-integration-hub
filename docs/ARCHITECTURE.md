# Architecture

## Overview

Chatbot Integration Hub follows a **pipeline architecture** where each component has a single, well-defined responsibility. Messages flow through the system in a predictable sequence, making the codebase easy to debug and extend.

## Data Flow

```mermaid
flowchart LR
    A[Chatbot Platform] -->|HTTP POST /webhook| B[Webhook Handler]
    B -->|Pydantic validation| C[Intent Router]
    C -->|create_ticket / check_ticket_status| D[Ticket System]
    C -->|search_knowledge| E[Knowledge Base]
    C -->|lookup_user| F[User Lookup]
    C -->|unknown intent| G[Fallback]
    D --> H[Response Formatter]
    E --> H
    F --> H
    G --> H
    H -->|Standardised JSON| A
```

## Component Responsibilities

| Component | File | Responsibility |
|---|---|---|
| **Webhook Handler** | `src/webhook_handler.py` | Receives HTTP requests, validates payloads with Pydantic |
| **Intent Router** | `src/intent_router.py` | Maps `intent` to the correct integration class |
| **Ticket System** | `src/integrations/ticket_system.py` | Creates and queries support tickets (ServiceNow mock) |
| **Knowledge Base** | `src/integrations/knowledge_base.py` | Searches articles by relevance |
| **User Lookup** | `src/integrations/user_lookup.py` | Retrieves customer profile data |
| **Response Formatter** | `src/response_formatter.py` | Produces the standard JSON response structure |
| **Logger** | `src/logger.py` | JSON-structured logging for every event |

## Design Principles

- **Open/Closed Principle** — new integrations are added without modifying existing code.
- **Inheritance & Abstraction** — every integration extends `BaseIntegration` which enforces `execute()`, `validate_response()`, and `handle_error()`.
- **Structured Error Handling** — exceptions are caught, logged, and returned as clean error responses; never propagated as raw stack traces.
- **JSON Logging** — every webhook, routing decision, integration call, and response is logged in machine-parseable JSON.
- **Pydantic Validation** — all incoming data is validated before any business logic runs.

## Request / Response Example

**Request:**

```json
{
  "user_id": "USR001",
  "message": "How do I reset my password?",
  "intent": "search_knowledge",
  "session_id": "sess-abc-123",
  "metadata": null
}
```

**Response:**

```json
{
  "response_text": "I found 1 article(s). Top result: **How to reset your online banking password** — Go to the login page and click 'Forgot password'...",
  "metadata": {
    "articles_found": 1,
    "top_article_id": "KB001"
  },
  "suggested_actions": ["See more results", "Create support ticket"],
  "status": "success"
}
```
