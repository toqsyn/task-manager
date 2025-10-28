import logging
from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.api.router import router
from app.admin.admin import init_admin
from app.core.limiter import limiter, rate_limit_middleware
from app.core.logging_config import setup_logging
from app.core.middleware import log_request

# Initialize logging before app
setup_logging()
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title=settings.APP_TITLE)

# Middleware
app.middleware("http")(rate_limit_middleware)
app.middleware("http")(log_request)

# Admin panel init on startup
@app.on_event("startup")
async def startup_event() -> None:
    logger.info("Application startup initiated")
    await init_admin(app)
    logger.info("Admin initialized successfully")

# Shutdown logging
@app.on_event("shutdown")
async def shutdown_event() -> None:
    logger.info("Application shutdown")
        
# Rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Routers
app.include_router(router)
