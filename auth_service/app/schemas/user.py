from typing import Optional
from fastapi_users import schemas
from app.core.enums import UserRole


class UserRead(schemas.BaseUser[int]):
    telegram_id: str
    username: str
    full_name: Optional[str] = None
    role: UserRole


class UserCreate(schemas.BaseUserCreate):
    telegram_id: str
    username: str
    full_name: Optional[str] = None
    role: Optional[UserRole] = UserRole.STUDENT


class UserUpdate(schemas.BaseUserUpdate):
    telegram_id: Optional[str] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
