import json
import logging
import sys
from datetime import UTC, datetime

from config.env import env


class JsonFormatter(logging.Formatter):
    """Structured JSON log formatter for production-ready observability."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def get_logger(name: str = "tornado_template") -> logging.Logger:
    """Return a configured logger instance."""
    log = logging.getLogger(name)
    if not log.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        log.addHandler(handler)
        log.propagate = False
    log.setLevel(getattr(logging, env.LOG_LEVEL, logging.INFO))
    return log


logger = get_logger()
