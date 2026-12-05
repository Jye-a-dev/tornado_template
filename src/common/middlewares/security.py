import time
from collections import deque

import tornado.web

from common.exceptions.app_error import TooManyRequestsError
from config.env import env


class SlidingWindowRateLimiter:
    """In-memory per-IP sliding-window rate limiter (60-second window)."""

    def __init__(self, max_requests_per_minute: int) -> None:
        self._limit = max_requests_per_minute
        self._window_seconds = 60.0
        self._hits: dict[str, deque[float]] = {}

    def check(self, client_ip: str) -> tuple[bool, int]:
        """Record a request for client_ip and return (allowed, remaining)."""
        now = time.monotonic()
        cutoff = now - self._window_seconds
        timestamps = self._hits.setdefault(client_ip, deque())

        while timestamps and timestamps[0] <= cutoff:
            timestamps.popleft()

        if len(timestamps) >= self._limit:
            return False, 0

        timestamps.append(now)
        remaining = max(0, self._limit - len(timestamps))
        return True, remaining


rate_limiter = SlidingWindowRateLimiter(env.RATE_LIMIT_PER_MINUTE)


def apply_security_headers(handler: tornado.web.RequestHandler) -> None:
    """Apply standard security and CORS headers to the response."""
    handler.set_header("X-Content-Type-Options", "nosniff")
    handler.set_header("X-Frame-Options", "DENY")
    handler.set_header("Referrer-Policy", "no-referrer")
    handler.set_header("X-XSS-Protection", "0")
    handler.set_header("Access-Control-Allow-Origin", env.CORS_ORIGIN)
    handler.set_header("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE, OPTIONS")
    handler.set_header(
        "Access-Control-Allow-Headers",
        "Content-Type, Authorization, X-Request-Id",
    )


def enforce_rate_limit(handler: tornado.web.RequestHandler) -> None:
    """Enforce per-IP rate limit and set X-RateLimit-* headers."""
    client_ip = handler.request.remote_ip or "unknown"
    allowed, remaining = rate_limiter.check(client_ip)
    handler.set_header("X-RateLimit-Limit", str(env.RATE_LIMIT_PER_MINUTE))
    handler.set_header("X-RateLimit-Remaining", str(remaining))
    if not allowed:
        raise TooManyRequestsError()
