import logging
from typing import Union, Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi_users import (
    BaseUserManager, FastAPIUsers, IntegerIDMixin, InvalidPasswordException,
)
from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase
from fastapi_users.authentication import (
    BearerTransport, JWTStrategy, AuthenticationBackend,
)

from app.db.db import get_session
from app.core.config import settings
from app.models.user import User
from app.schemas.user import UserCreate

logger = logging.getLogger(__name__)


async def get_user_db(session: AsyncSession = Depends(get_session)):
    logger.debug("Создание экземпляра SQLAlchemyUserDatabase")
    yield SQLAlchemyUserDatabase(session, User)


# ✅ Use CookieTransport instead of BearerTransport
bearer_transport = BearerTransport(tokenUrl='auth/jwt/login')


def get_jwt_strategy() -> JWTStrategy:
    logger.debug("Инициализация JWT стратегии")
    return JWTStrategy(secret=settings.SECRET_WORD, lifetime_seconds=3600)


auth_backend = AuthenticationBackend(
    name="jwt",               # backend name
    transport=bearer_transport,  # our CookieTransport
    get_strategy=get_jwt_strategy,
)


class UserManager(IntegerIDMixin, BaseUserManager[User, int]):
    async def validate_password(
        self,
        password: str,
        user: Union[UserCreate, User],
    ) -> None:
        if len(password) <= 7:
            logger.warning(
                f"Пароль слишком короткий для пользователя email={user.email}"
            )
            raise InvalidPasswordException(
                reason="Пароль должен быть длиннее 7 символов",
            )

        if user.email in password:
            logger.warning(
                f"Пароль содержит email пользователя email={user.email}"
            )
            raise InvalidPasswordException(
                reason="Пароль не должен содержать ваш email",
            )

        logger.debug(f"Пароль успешно прошёл проверку для email={user.email}")


async def get_user_manager(user_db=Depends(get_user_db)):
    logger.debug("Создание экземпляра UserManager")
    yield UserManager(user_db)


fastapi_users = FastAPIUsers[User, int](
    get_user_manager,
    [auth_backend],
)

current_user = fastapi_users.current_user(active=True)
current_superuser = fastapi_users.current_user(active=True, superuser=True)

UserDep = Annotated[User, Depends(current_user)]
