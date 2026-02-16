# Troubleshooting Guide

Common issues and their solutions when working with Chatbot Integration Hub.

---

## 1. Webhook returns 422 Unprocessable Entity

**Symptom:** POST to `/webhook` returns HTTP 422.

**Cause:** The request payload is missing required fields or has invalid types. Pydantic rejects the payload before it reaches the router.

**Solution:**
- Check that the JSON body contains all required fields: `user_id`, `message`, `intent`, `session_id`.
- All string fields must be non-empty.
- `metadata` is optional but must be an object or `null` if present.

**Example of a valid payload:**
```json
{
  "user_id": "USR001",
  "message": "Help me reset my password",
  "intent": "search_knowledge",
  "session_id": "sess-abc-123",
  "metadata": null
}
```

---

## 2. Webhook returns 500 Internal Server Error

**Symptom:** POST to `/webhook` returns HTTP 500.

**Cause:** An unhandled exception occurred in the integration layer.

**Solution:**
- Check the application logs (JSON output on stdout) for the `"Webhook processing failed"` entry.
- The `error` field in the log will contain the exception message.
- Common causes: missing environment variables, an integration returning unexpected data format.

---

## 3. Ticket not found when checking status

**Symptom:** Response says "Ticket INC... not found".

**Cause:** The ticket ID does not exist in the mock data store.

**Solution:**
- Pre-seeded tickets are `INC0012345` and `INC0012346`.
- If you created a ticket via the `create_ticket` intent, it exists only in memory for the current server session. Restarting the server resets the mock store.
- Pass the ticket ID in `metadata.ticket_id` or include it in the message text (e.g., "Status of INC0012345").

---

## 4. Knowledge base returns zero results

**Symptom:** Search returns `"total": 0`.

**Cause:** The query terms don't match any article titles, content, or tags.

**Solution:**
- The mock KB contains articles about: password reset, credit card statements, home loans, automatic payments (AvtaleGiro), and lost/stolen cards.
- Try queries with keywords like "password", "loan", "card", "payment".
- The search matches individual words, so shorter queries may match better.

---

## 5. User lookup returns "not found"

**Symptom:** Response says "User USR_XYZ not found in directory".

**Cause:** The user ID doesn't exist in the mock directory.

**Solution:**
- Available mock users are: `USR001`, `USR002`, `USR003`.
- Ensure the `user_id` field in the webhook payload matches one of these.

---

## 6. Server won't start — "ModuleNotFoundError"

**Symptom:** `uvicorn src.webhook_handler:app` fails with import errors.

**Solution:**
1. Make sure you're in the project root directory (`chatbot-integration-hub/`).
2. Activate the virtual environment: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows).
3. Install dependencies: `pip install -r requirements.txt`.
4. Run from the project root so Python can resolve the `src` and `config` packages:
   ```bash
   cd chatbot-integration-hub
   uvicorn src.webhook_handler:app --reload
   ```

---

## Getting More Help

- Check the OpenAPI docs at `http://localhost:8000/docs` when the server is running.
- All events are logged in JSON to stdout — pipe to `jq` for readable output:
  ```bash
  uvicorn src.webhook_handler:app 2>&1 | python -m json.tool
  ```
