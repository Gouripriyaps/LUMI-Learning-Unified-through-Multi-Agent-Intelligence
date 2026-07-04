"""
LUMI Structured Logger
JSON-formatted structured logging for all components.
"""

import logging
import sys
import json
from datetime import datetime, timezone
from backend.config import get_settings


class StructuredFormatter(logging.Formatter):
    """JSON structured log formatter."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info and record.exc_info[0]:
            log_entry["exception"] = self.formatException(record.exc_info)
        if hasattr(record, "agent_name"):
            log_entry["agent"] = record.agent_name
        if hasattr(record, "session_id"):
            log_entry["session_id"] = record.session_id
        return json.dumps(log_entry)


def setup_logging():
    """Configure structured logging for the entire application."""
    settings = get_settings()

    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.LOG_LEVEL, logging.INFO))

    # Clear existing handlers
    root_logger.handlers.clear()

    # Console handler with structured JSON
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(StructuredFormatter())
    root_logger.addHandler(console_handler)

    # Suppress noisy third-party loggers
    for noisy in ["httpcore", "httpx", "urllib3", "asyncio"]:
        logging.getLogger(noisy).setLevel(logging.WARNING)

    logging.getLogger("lumi").info("📋 Logging initialized")
