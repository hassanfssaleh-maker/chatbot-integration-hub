"""Application configuration loaded from environment variables."""

import os


# Server settings
HOST: str = os.getenv("APP_HOST", "0.0.0.0")
PORT: int = int(os.getenv("APP_PORT", "8000"))
DEBUG: bool = os.getenv("APP_DEBUG", "false").lower() == "true"

# Logging
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT: str = "json"

# Integration endpoints (would be real URLs in production)
TICKET_SYSTEM_URL: str = os.getenv(
    "TICKET_SYSTEM_URL", "https://mock-servicenow.example.com/api"
)
KNOWLEDGE_BASE_URL: str = os.getenv(
    "KNOWLEDGE_BASE_URL", "https://mock-kb.example.com/api"
)
USER_LOOKUP_URL: str = os.getenv(
    "USER_LOOKUP_URL", "https://mock-users.example.com/api"
)

# API keys (would be secrets in production)
TICKET_SYSTEM_API_KEY: str = os.getenv("TICKET_SYSTEM_API_KEY", "mock-key-ticket")
KNOWLEDGE_BASE_API_KEY: str = os.getenv("KNOWLEDGE_BASE_API_KEY", "mock-key-kb")
USER_LOOKUP_API_KEY: str = os.getenv("USER_LOOKUP_API_KEY", "mock-key-user")

# Timeouts (seconds)
INTEGRATION_TIMEOUT: int = int(os.getenv("INTEGRATION_TIMEOUT", "30"))
