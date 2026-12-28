"""Rate limiting for the chat endpoint using SlowAPI."""

from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address


def build_limiter(settings):
    return Limiter(
        key_func=get_remote_address,
        default_limits=[],
        headers_enabled=True,
        enabled=settings.rate_limit_enabled,
        key_prefix="askz",
    )


async def rate_limit_handler(request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={
            "detail": "Rate limit exceeded. Please wait before sending more questions.",
            "limit": exc.detail,
        },
        headers={"Retry-After": "60"},
    )
