# crud/groups.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models import Group, group_students
from sqlalchemy import insert

async def create_group(db: AsyncSession, name: str, manager_id: int) -> Group:
    group = Group(name=name, manager_id=manager_id)
    db.add(group)
    await db.commit()
    await db.refresh(group)
    return group

async def get_groups(db: AsyncSession):
    result = await db.execute(select(Group))
    return result.scalars().all()

async def get_group(db: AsyncSession, group_id: int):
    result = await db.execute(select(Group).where(Group.id == group_id))
    return result.scalar_one_or_none()

async def add_student_to_group(db: AsyncSession, group_id: int, student_id: int):
    stmt = insert(group_students).values(group_id=group_id, student_id=student_id)
    await db.execute(stmt)
    await db.commit()
