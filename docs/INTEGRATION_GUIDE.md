# Integration Guide — Adding a New Integration

This guide explains how to add a new external system integration to the Chatbot Integration Hub. The architecture is designed so that new integrations can be added **without modifying existing code**.

---

## Step 1: Create the Integration Class

Create a new file in `src/integrations/`. For example, `src/integrations/crm_system.py`:

```python
"""CRM system integration."""

from typing import Any
from src.integrations.base import BaseIntegration
from src.logger import get_logger, log_event

logger = get_logger(__name__)


class CRMIntegration(BaseIntegration):
    name: str = "crm_system"

    async def execute(self, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            # Your integration logic here
            customer_id = payload.get("user_id", "")
            # In production: call the CRM REST API
            data = {"customer_id": customer_id, "status": "active"}
            log_event(logger, "CRM lookup completed", customer_id=customer_id)
            return {"status": "success", "data": data}
        except Exception as exc:
            return self.handle_error(exc, context=payload)
```

Your class **must**:
- Inherit from `BaseIntegration`
- Set a unique `name` attribute
- Implement the `async execute(payload)` method
- Return `{"status": "success", "data": ...}` on success
- Use `self.handle_error()` for errors

## Step 2: Register the Intent in the Router

Open `src/intent_router.py` and add two things:

1. **Import** your integration:
   ```python
   from src.integrations.crm_system import CRMIntegration
   ```

2. **Add the intent mapping**:
   ```python
   _crm = CRMIntegration()

   INTENT_MAP["lookup_crm"] = _crm
   ```

3. **Add a formatting case** in `_format_integration_result()`:
   ```python
   if intent == "lookup_crm":
       return formatter.format_success(
           response_text=f"Customer {data.get('customer_id')} is {data.get('status')}.",
           metadata=data,
       )
   ```

## Step 3: Add Tests

Create `tests/test_crm_integration.py`:

```python
import pytest
from src.integrations.crm_system import CRMIntegration

class TestCRMIntegration:
    @pytest.mark.asyncio
    async def test_lookup_returns_success(self):
        integration = CRMIntegration()
        result = await integration.execute({"user_id": "USR001"})
        assert result["status"] == "success"
```

Run all tests to make sure nothing is broken:

```bash
pytest -v
```

## Step 4: Update Documentation

- Add a row to the component table in `docs/ARCHITECTURE.md`
- Add a test curl command to `examples/test_requests.sh`
- Update the Mermaid diagram if needed

---

## Checklist

- [ ] New file in `src/integrations/` inheriting `BaseIntegration`
- [ ] Intent registered in `INTENT_MAP` in `src/intent_router.py`
- [ ] Response formatting added in `_format_integration_result()`
- [ ] Tests written and passing
- [ ] Documentation updated
