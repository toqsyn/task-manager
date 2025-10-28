from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String, Text, Enum, DateTime
from .base import Base
from app.core.enums import TaskStatus
from typing import Optional
from datetime import datetime


class Task(Base):
    __tablename__ = "tasks"

    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[TaskStatus] = mapped_column(Enum(TaskStatus), default=TaskStatus.new)
    student_id: Mapped[int] = mapped_column(Integer, nullable=False)   # user_id из auth-service
    group_id: Mapped[int] = mapped_column(Integer, nullable=False)     # group_id из group-service
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True) # type: ignore
    created_by: Mapped[int] = mapped_column(Integer, nullable=False)
