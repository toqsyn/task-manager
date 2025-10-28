from sqlalchemy import String, Integer, ForeignKey, Table, Column, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base


class Group(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    manager_id: Mapped[int] = mapped_column(Integer, nullable=False)  # user_id из auth-service
    created_by: Mapped[int] = mapped_column(Integer, nullable=False)


group_students = Table(
    "group_students",
    Base.metadata,
    Column("group_id", ForeignKey("groups.id", ondelete="CASCADE"), primary_key=True),
    Column("student_id", Integer, primary_key=True, index=True),  # id из user-сервиса
    UniqueConstraint("group_id", "student_id", name="uq_group_student"),
)
