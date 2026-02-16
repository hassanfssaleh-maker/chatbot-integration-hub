#!/usr/bin/env bash
# =============================================================================
# Test requests for Chatbot Integration Hub
# Start the server first:  uvicorn src.webhook_handler:app --reload
# =============================================================================

BASE_URL="${BASE_URL:-http://localhost:8000}"

echo "===== Health Check ====="
curl -s "$BASE_URL/health" | python -m json.tool
echo ""

echo "===== Search Knowledge Base ====="
curl -s -X POST "$BASE_URL/webhook" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USR001",
    "message": "How do I reset my password?",
    "intent": "search_knowledge",
    "session_id": "sess-001",
    "metadata": null
  }' | python -m json.tool
echo ""

echo "===== Create Ticket ====="
curl -s -X POST "$BASE_URL/webhook" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USR002",
    "message": "My laptop screen is broken and I cannot work",
    "intent": "create_ticket",
    "session_id": "sess-002",
    "metadata": {"priority": "high", "title": "Broken laptop screen"}
  }' | python -m json.tool
echo ""

echo "===== Check Ticket Status ====="
curl -s -X POST "$BASE_URL/webhook" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USR001",
    "message": "What is the status of my ticket?",
    "intent": "check_ticket_status",
    "session_id": "sess-003",
    "metadata": {"ticket_id": "INC0012345"}
  }' | python -m json.tool
echo ""

echo "===== Lookup User ====="
curl -s -X POST "$BASE_URL/webhook" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USR003",
    "message": "Look up my information",
    "intent": "lookup_user",
    "session_id": "sess-004",
    "metadata": null
  }' | python -m json.tool
echo ""

echo "===== Fallback (Unknown Intent) ====="
curl -s -X POST "$BASE_URL/webhook" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USR001",
    "message": "What is the weather today?",
    "intent": "weather_forecast",
    "session_id": "sess-005",
    "metadata": null
  }' | python -m json.tool
echo ""

echo "===== Invalid Payload (Missing Fields) ====="
curl -s -X POST "$BASE_URL/webhook" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "This should fail"
  }' | python -m json.tool
echo ""

echo "===== All tests complete ====="
