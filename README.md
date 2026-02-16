# Chatbot Integration Hub

A Python application that demonstrates how a conversational AI platform integrates with external enterprise systems. The hub receives webhook payloads from a chatbot platform, routes them by intent to the correct back-end integration, and returns a standardised response.

Built as a portfolio project to demonstrate practical integration skills relevant for conversational AI platforms like Boost.AI.

---

## Architecture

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

**Flow:** Chatbot Platform ➜ Webhook Handler ➜ Intent Router ➜ Integration ➜ Response Formatter ➜ Chatbot Platform

---

## Project Structure

```
chatbot-integration-hub/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── settings.py              # Configuration via environment variables
├── src/
│   ├── __init__.py
│   ├── webhook_handler.py       # FastAPI app – POST /webhook, GET /health
│   ├── intent_router.py         # Routes messages by intent to integrations
│   ├── integrations/
│   │   ├── __init__.py
│   │   ├── base.py              # Abstract base class for all integrations
│   │   ├── ticket_system.py     # Mock ServiceNow integration
│   │   ├── knowledge_base.py    # Mock knowledge base search
│   │   └── user_lookup.py       # Mock user directory lookup
│   ├── response_formatter.py    # Standardises responses for the chatbot platform
│   └── logger.py                # JSON-structured logging
├── tests/
│   ├── __init__.py
│   ├── test_webhook.py          # Webhook endpoint & validation tests
│   ├── test_intent_router.py    # Routing logic tests
│   └── test_integrations.py     # Integration unit tests
├── docs/
│   ├── ARCHITECTURE.md          # Detailed architecture with Mermaid diagram
│   ├── INTEGRATION_GUIDE.md     # How to add a new integration (step-by-step)
│   └── TROUBLESHOOTING.md       # Common issues and solutions
└── examples/
    ├── sample_webhook_payload.json
    ├── sample_ticket_response.json
    └── test_requests.sh         # Ready-to-run curl commands
```

---

## Quick Start

### Prerequisites

- Python 3.11+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/chatbot-integration-hub.git
cd chatbot-integration-hub

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Linux / Mac
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt
```

### Run the Server

```bash
uvicorn src.webhook_handler:app --reload
```

The API is now available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

### Run Tests

```bash
pytest -v
```

---

## Usage Examples

### Health Check

```bash
curl http://localhost:8000/health
```

### Search the Knowledge Base

```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USR001",
    "message": "How do I reset my password?",
    "intent": "search_knowledge",
    "session_id": "sess-001",
    "metadata": null
  }'
```

### Create a Support Ticket

```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USR002",
    "message": "My laptop screen is broken",
    "intent": "create_ticket",
    "session_id": "sess-002",
    "metadata": {"priority": "high", "title": "Broken laptop screen"}
  }'
```

### Check Ticket Status

```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USR001",
    "message": "Status of INC0012345",
    "intent": "check_ticket_status",
    "session_id": "sess-003",
    "metadata": {"ticket_id": "INC0012345"}
  }'
```

### Look Up User

```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USR001",
    "message": "Look up my info",
    "intent": "lookup_user",
    "session_id": "sess-004",
    "metadata": null
  }'
```

Or run all examples at once:

```bash
bash examples/test_requests.sh
```

---

## Supported Intents

| Intent | Integration | Description |
|---|---|---|
| `create_ticket` | Ticket System | Creates a new support incident |
| `check_ticket_status` | Ticket System | Retrieves the status of an existing ticket |
| `search_knowledge` | Knowledge Base | Searches articles by keyword relevance |
| `lookup_user` | User Lookup | Returns user profile data |
| `fallback` | — | Default response for unrecognised intents |

---

## How to Add a New Integration

1. **Create** a new class in `src/integrations/` that inherits from `BaseIntegration` and implements `execute()`.
2. **Register** the intent in `INTENT_MAP` inside `src/intent_router.py`.
3. **Format** the response by adding a case in `_format_integration_result()`.
4. **Test** by adding a new test file and running `pytest -v`.

See [docs/INTEGRATION_GUIDE.md](docs/INTEGRATION_GUIDE.md) for the full step-by-step guide.

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.11+ | Core language |
| FastAPI | Web framework (async, auto-docs) |
| Uvicorn | ASGI server |
| Pydantic | Request/response validation |
| pytest | Testing framework |
| Python logging | JSON-structured event logging |

---

## Documentation

- [Architecture](docs/ARCHITECTURE.md) — system design and data flow diagrams
- [Integration Guide](docs/INTEGRATION_GUIDE.md) — how to add new integrations
- [Troubleshooting](docs/TROUBLESHOOTING.md) — common issues and solutions

---

## About the Author

Built by **Hassan Saleh** — 4 years of hands-on experience building and operating chatbot integrations with Boost.AI at DNB, including ServiceNow API integrations, knowledge base management, and conversation flow optimization.

This project reflects real-world patterns from enterprise chatbot deployments: webhook-based communication, intent routing, structured error handling, and comprehensive logging — the same challenges faced daily by integration support engineers at conversational AI companies.
