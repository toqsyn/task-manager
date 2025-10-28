import logging
from fastapi import Request
from starlette.responses import Response

logger = logging.getLogger(__name__)

async def log_request(request: Request, call_next) -> Response:
    """
    Middleware to log each incoming HTTP request and its response status.
    """
    logger.info("Incoming request: %s %s", request.method, request.url)
    response = await call_next(request)
    logger.info("Response status: %s", response.status_code)
    return response
