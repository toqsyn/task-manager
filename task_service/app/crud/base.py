import logging
from typing import Any, Type, TypeVar, Generic
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi.encoders import jsonable_encoder

ModelType = TypeVar("ModelType")
logger = logging.getLogger(__name__)


class CRUDBase(Generic[ModelType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model

    async def get(
        self,
        obj_id: int,
        session: AsyncSession,
    ) -> ModelType | None:
        logger.debug(f"Запрос объекта id={obj_id} из {self.model.__name__}")
        result = await session.execute(
            select(self.model).where(self.model.id == obj_id)
        )
        obj = result.scalars().first()
        if obj is None:
            logger.warning(f"Объект id={obj_id} не найден в {self.model.__name__}")
        else:
            logger.debug(f"Объект id={obj_id} найден в {self.model.__name__}")
        return obj

    async def get_multi(
        self,
        session: AsyncSession,
    ) -> list[ModelType]:
        logger.debug(f"Запрос всех объектов из {self.model.__name__}")
        result = await session.execute(select(self.model))
        objs = result.scalars().all()
        logger.debug(f"Найдено {len(objs)} объектов в {self.model.__name__}")
        return objs

    async def create(
        self,
        obj_in: Any,
        session: AsyncSession,
    ) -> ModelType:
        obj_data = (
            obj_in.model_dump() if hasattr(obj_in, "model_dump") else obj_in
        )

        db_obj = self.model(**obj_data)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)

        logger.info(f"Создан новый объект id={db_obj.id} в {self.model.__name__}")
        return db_obj

    async def update(
        self,
        db_obj: ModelType,
        obj_in: Any,
        session: AsyncSession,
    ) -> ModelType:
        update_data = (
            obj_in.model_dump(exclude_unset=True)
            if hasattr(obj_in, "model_dump")
            else obj_in
        )

        immutable_fields = {"id", "created_at"}
        for field, value in update_data.items():
            if field not in immutable_fields and hasattr(db_obj, field):
                setattr(db_obj, field, value)

        await session.commit()
        await session.refresh(db_obj)

        logger.info(f"Объект id={db_obj.id} обновлён в {self.model.__name__}")
        return db_obj

    async def remove(
        self,
        db_obj: ModelType,
        session: AsyncSession,
    ) -> ModelType:
        obj_id = getattr(db_obj, "id", None)
        await session.delete(db_obj)
        await session.commit()

        logger.info(f"Объект id={obj_id} удалён из {self.model.__name__}")
        return db_obj

    async def get_multi_by_user(
        self,
        session: AsyncSession,
        user_id: int,
    ) -> list[ModelType]:
        logger.debug(
            f"Запрос объектов пользователя user_id={user_id} из {self.model.__name__}"
        )
        result = await session.execute(
            select(self.model).where(self.model.user_id == user_id)
        )
        objs = result.scalars().all()
        logger.debug(
            f"Найдено {len(objs)} объектов в {self.model.__name__} для user_id={user_id}"
        )
        return objs
