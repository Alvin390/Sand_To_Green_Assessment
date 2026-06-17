"""A small in-memory rate limiter.

This is deliberately simple. It uses a sliding window per client key, held in
process memory, guarded by a lock because FastAPI serves sync endpoints from a
threadpool. It does the job for a single instance and a demo.

What it is not: shared state. Across multiple workers or after a restart the
counts reset, so a real deployment would move this to Redis or enforce it at the
gateway. That tradeoff is called out in the README rather than hidden here.
"""
import threading
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request, status

from .config import settings


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        """Record a hit for `key` and report whether it's within the limit."""
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            hits = self._hits[key]
            while hits and hits[0] < cutoff:
                hits.popleft()
            if len(hits) >= self.max_requests:
                return False
            hits.append(now)
            return True

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


limiter = RateLimiter(settings.rate_limit_per_minute)


def rate_limit_dependency(request: Request) -> None:
    client = request.client.host if request.client else "unknown"
    if not limiter.allow(client):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Give it a minute and try again.",
        )
