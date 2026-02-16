"""JSON-structured logging for all integration events."""

import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any

from config import settings


class JSONFormatter(logging.Formatter):
    """Formats log records as JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if hasattr(record, "extra_data"):
            log_entry["data"] = record.extra_data
        if record.exc_info and record.exc_info[1]:
            log_entry["exception"] = str(record.exc_info[1])
        return json.dumps(log_entry)


def get_logger(name: str) -> logging.Logger:
    """Create a logger with JSON formatting.

    Args:
        name: Logger name, typically the module name.

    Returns:
        Configured logger instance.
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
        logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))

    return logger


def log_event(logger: logging.Logger, message: str, **kwargs: Any) -> None:
    """Log a structured event with additional data.

    Args:
        logger: The logger instance to use.
        message: Human-readable event description.
        **kwargs: Additional key-value data to include in the log entry.
    """
    extra = {"extra_data": kwargs} if kwargs else {}
    logger.info(message, extra=extra)
