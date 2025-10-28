import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from typing import Annotated
from app.core.config import settings
from fastapi import Depends

logger = logging.getLogger(__name__)

# движок
engine = create_async_engine(settings.DATABASE_URL, echo=False)

# фабрика сессий
async_session = async_sessionmaker(engine, expire_on_commit=False)


async def get_session():
    logger.debug("Создание новой сессии базы данных")
    try:
        async with async_session() as session:
            yield session
    except Exception as e:
        logger.error(f"Ошибка работы сессии БД: {e}")
        raise
    finally:
        logger.debug("Закрытие сессии базы данных")


SessionDep = Annotated[AsyncSession, Depends(get_session)]
