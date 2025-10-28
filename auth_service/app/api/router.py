import logging
from fastapi import APIRouter
from app.core.user import auth_backend, fastapi_users
from app.schemas.user import UserCreate, UserRead, UserUpdate

router = APIRouter()
logger = logging.getLogger(__name__)

# Аутентификация (JWT)
router.include_router(
    fastapi_users.get_auth_router(auth_backend),
    prefix="/auth/jwt",
    tags=["auth"],
)

# Регистрация пользователей
router.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate),
    prefix="/auth",
    tags=["auth"],
)

# Управление пользователями
router.include_router(
    fastapi_users.get_users_router(UserRead, UserCreate, UserUpdate),
    prefix="/users",
    tags=["users"],
)
