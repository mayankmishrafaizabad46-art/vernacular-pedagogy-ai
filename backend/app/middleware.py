"""Lightweight per-IP sliding-window rate limiting middleware for FastAPI."""
from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import settings

_EXEMPT_PATHS = {"/", "/api/health", "/docs", "/redoc", "/openapi.json"}


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests_per_minute: int | None = None):
        super().__init__(app)
        self._limit = max_requests_per_minute
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    async def dispatch(self, request: Request, call_next):
        if request.url.path in _EXEMPT_PATHS or request.method == "OPTIONS":
            return await call_next(request)

        limit = self._limit if self._limit is not None else settings.RATE_LIMIT_PER_MINUTE
        if limit <= 0:
            return await call_next(request)

        client_ip = (
            request.headers.get("x-forwarded-for", "").split(",")[0].strip()
            or (request.client.host if request.client else "unknown")
        )
        now = time.monotonic()
        window_start = now - 60.0

        with self._lock:
            dq = self._hits[client_ip]
            while dq and dq[0] < window_start:
                dq.popleft()
            if len(dq) >= limit:
                retry_after = max(1, int(60 - (now - dq[0])))
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": f"Rate limit exceeded ({limit} requests/min). Please slow down and try again.",
                        "retry_after_seconds": retry_after,
                    },
                    headers={
                        "Retry-After": str(retry_after),
                        "X-RateLimit-Limit": str(limit),
                        "X-RateLimit-Remaining": "0",
                    },
                )
            dq.append(now)
            remaining = max(0, limit - len(dq))

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response
