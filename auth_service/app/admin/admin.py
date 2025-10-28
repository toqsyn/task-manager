import logging
from fastapi import FastAPI
from starlette.requests import Request
from starlette.responses import RedirectResponse
from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend

from app.models.user import User
from app.db.db import engine, get_session
from app.core.user import get_user_manager, UserManager, User
from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase

logger = logging.getLogger(__name__)


class AdminAuth(AuthenticationBackend):
    def __init__(self, secret_key: str, user_manager: UserManager):
        super().__init__(secret_key)
        self.user_manager = user_manager

    async def login(self, request: Request) -> bool:
        form = await request.form()
        email, password = form["username"], form["password"]

        async for session in get_session():
            user_db = SQLAlchemyUserDatabase(session, User)
            user = await user_db.get_by_email(email)

            if user:
                verified, _ = self.user_manager.password_helper.verify_and_update(
                    password, user.hashed_password
                )
                if verified and user.is_superuser:
                    request.session["user_id"] = user.id
                    logger.info(f"Администратор {email} успешно вошёл в систему")
                    return True

            logger.warning(f"Неудачная попытка входа в админку: {email}")
            break

        return False

    async def logout(self, request: Request) -> bool:
        user_id = request.session.get("user_id")
        request.session.clear()
        logger.info(f"Администратор {user_id} вышел из системы")
        return True

    async def authenticate(self, request: Request) -> bool | RedirectResponse:
        user_id = request.session.get("user_id")

        if not user_id:
            logger.warning("Попытка доступа к админке без авторизации")
            return RedirectResponse(request.url_for("admin:login"), status_code=302)

        async for session in get_session():
            user_db = SQLAlchemyUserDatabase(session, User)
            user = await user_db.get(user_id)
            if user and user.is_superuser:
                logger.debug(f"Администратор {user.email} успешно аутентифицирован")
                return True
            break

        request.session.clear()
        logger.warning(f"Неудачная аутентификация, user_id={user_id}")
        return RedirectResponse(request.url_for("admin:login"), status_code=302)


class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.email, User.is_active, User.is_superuser]
    column_searchable_list = [User.email]
    column_sortable_list = [User.id, User.email]
    form_columns = [User.email, User.is_active, User.is_superuser, User.hashed_password]
    icon = "fa-solid fa-user"


async def init_admin(app: FastAPI):
    async for user_manager in get_user_manager():
        authentication_backend = AdminAuth(secret_key="supersecret", user_manager=user_manager)

    admin = Admin(app, engine, authentication_backend=authentication_backend)
    admin.add_view(UserAdmin)

    logger.info("Админ-панель успешно инициализирована")
