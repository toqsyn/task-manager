import logging
from fastapi import Request
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)


async def user_login_key_func(request: Request):
    if request.url.path == "/auth/jwt/login" and request.method == "POST":
        form = await request.form()
        username = form.get("username") or "anonymous"
        username = username.lower()
        logger.debug(f"Попытка входа: пользователь={username}, IP={request.client.host}")
        return username
    return request.client.host


limiter = Limiter(key_func=user_login_key_func)


async def rate_limit_middleware(request: Request, call_next):
    if request.url.path == "/auth/jwt/login":
        try:
            return await limiter.limit("20/minute")(call_next)(request)
        except RateLimitExceeded:
            form = await request.form()
            username = form.get("username") or "anonymous"
            username = username.lower()
            logger.warning(
                f"Превышен лимит попыток входа для пользователя={username}, IP={request.client.host}"
            )
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Слишком много попыток входа. Попробуйте позже."
                },
            )
    return await call_next(request)
