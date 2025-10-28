import logging
from typing import List, Optional

from sqlalchemy import select
from app.db.db import SessionDep
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from fastapi import APIRouter, HTTPException, Query
from app.core.user import ensure_student, get_current_user
from fastapi.params import Depends
from app.models.task import Task

from app.core.enums import TaskStatus
from app.core.group import get_group_by_student

router = APIRouter(prefix='/tasks', tags=['Tasks'])

@router.post("/", response_model=TaskRead)
async def create_new_task(
    new_task: TaskCreate,
    session: SessionDep,
    user=Depends(get_current_user),
):
    token = user["token"]
    data = new_task.model_dump()
    data["created_by"] = user.get("id")

    # ✅ Проверяем студента
    await ensure_student(data["student_id"], token)

    # ✅ Узнаём группу
    group = await get_group_by_student(data["student_id"], token)
    data["group_id"] = group["id"]

    # ✅ Создаём Task
    task_db = Task(**data)
    session.add(task_db)    
    await session.commit()
    await session.refresh(task_db)

    return task_db

@router.get("/", response_model=List[TaskRead])
async def list_tasks(
    session: SessionDep,
    user=Depends(get_current_user),
    student_id: Optional[int] = Query(None),
    group_id: Optional[int] = Query(None),
    status: Optional[TaskStatus] = Query(None),
):
    query = select(Task)

    if student_id:
        query = query.where(Task.student_id == student_id)

    if status:
        query = query.where(Task.status == status)

    # если фильтруем по группе → нужно спросить group-service
    if group_id:
        # получаем студентов этой группы
        group = await get_group_by_student(student_id=None, group_id=group_id)
        student_ids = [s["id"] for s in group["students"]]
        query = query.where(Task.student_id.in_(student_ids))

    result = await session.execute(query)
    return result.scalars().all()

@router.get("/{task_id}", response_model=TaskRead)
async def get_task(
    task_id: int,
    session: SessionDep,
    user=Depends(get_current_user),
):
    task = await session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: int,
    task_update: TaskUpdate,
    session: SessionDep,
    user=Depends(get_current_user),
):
    task = await session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    role = user.get("role")
    user_id = user.get("id")

    # студент может менять только свои задачи и только статус
    if role == "student":
        if task.student_id != user_id:
            raise HTTPException(status_code=403, detail="Not allowed")
        if "status" not in task_update.model_dump(exclude_unset=True):
            raise HTTPException(status_code=403, detail="Students can only change status")

    # обновляем
    for field, value in task_update.model_dump(exclude_unset=True).items():
        setattr(task, field, value)

    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


