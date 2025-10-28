import logging
from app.db.db import SessionDep
from app.schemas.group import GroupCreate, GroupRead, GroupUpdate, GroupCreateWithStudents, GroupReadStudents, AddStudentRequest, AddStudentResponse
from fastapi import APIRouter, HTTPException
from app.core.user import get_current_user, get_user_by_id
from fastapi.params import Depends
from app.models.group import Group, group_students
from sqlalchemy import select, insert
from app.core.roles import require_role

router = APIRouter(prefix='/groups', tags=['Groups'])
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


@router.get("/me-test")
async def me_test(user: dict = Depends(get_current_user)):
    return user

@router.post('/', response_model=GroupRead, dependencies=[Depends(require_role("teacher", "admin"))])
async def create_new_group(
    new_group: GroupCreate,
    session: SessionDep,
    user = Depends(get_current_user)
) ->GroupRead:
    data = new_group.model_dump()
    data['created_by'] = user.get('id')

    # ✅ Проверяем manager_id
    if data.get("manager_id"):
        manager = await get_user_by_id(data["manager_id"])
        if manager.get("role") != "manager":
            raise HTTPException(status_code=400, detail="This user is not a manager")

    # ✅ Проверяем student_ids
    for sid in data.get("student_ids", []):
        student = await get_user_by_id(sid)
        if student.get("role") != "student":
            raise HTTPException(status_code=400, detail=f"User {sid} is not a student")

    group_db = Group(**data)
    session.add(group_db)
    await session.commit()
    await session.refresh(group_db)
    return group_db

@router.post('/with_students', response_model=GroupReadStudents)
async def create_new_group_with_students(
    new_group: GroupCreateWithStudents,
    session: SessionDep,
    user = Depends(get_current_user)
) ->GroupReadStudents:
    data = new_group.model_dump()
    data['created_by'] = user.get('id')
    #check manager_id
    #check student_ids
    student_ids = data.pop("student_ids", [])

    group_db = Group(**data)
    session.add(group_db)
    await session.flush()

    if new_group.student_ids:
        values = [
            {"group_id": group_db.id, "student_id": sid}
            for sid in new_group.student_ids
        ]
        await session.execute(insert(group_students), values)

    await session.commit()
    await session.refresh(group_db)
    return group_db


# @router.get('/', response_model=list[GroupRead])
# async def get_all_groups(
#     session: SessionDep,
#     user = Depends(get_current_user)
# ) -> list[GroupRead]:
#     groups = await session.execute(select(Group))
#     return groups.scalars().all()

@router.get('/', response_model=list[GroupRead])
async def get_all_groups(
    session: SessionDep,
    user=Depends(get_current_user)
) -> list[GroupRead]:
    # 1. Получаем все группы
    groups = (await session.execute(select(Group))).scalars().all()

    # 2. Собираем все group_id
    group_ids = [g.id for g in groups]
    if not group_ids:
        return []

    # 3. Получаем все связи из group_students
    result = await session.execute(
        select(group_students.c.group_id, group_students.c.student_id)
        .where(group_students.c.group_id.in_(group_ids))
    )
    rows = result.fetchall()

    # 4. Преобразуем в словарь { group_id: [student_ids] }
    group_to_students: dict[int, list[int]] = {}
    for group_id, student_id in rows:
        group_to_students.setdefault(group_id, []).append(student_id)

    # 5. Маппим обратно в Pydantic-модели
    response: list[GroupRead] = []
    for g in groups:
        response.append(
            GroupRead(
                id=g.id,
                name=g.name,
                manager_id=g.manager_id,
                created_by=g.created_by,
                created_at=g.created_at,
                updated_at=g.updated_at,
                student_ids=group_to_students.get(g.id, []),
            )
        )

    return response


@router.get('/{id}', response_model=GroupRead)
async def get_group_by_id(
    session: SessionDep,
    id: int,
    user=Depends(get_current_user)
) -> GroupRead:
    # 1. Получаем группу
    group = await session.get(Group, id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    # 2. Получаем студентов этой группы
    result = await session.execute(
        select(group_students.c.student_id).where(group_students.c.group_id == id)
    )
    student_ids = [row[0] for row in result.fetchall()]

    # 3. Возвращаем Pydantic-модель
    return GroupRead(
        id=group.id,
        name=group.name,
        manager_id=group.manager_id,
        created_by=group.created_by,
        created_at=group.created_at,
        updated_at=group.updated_at,
        student_ids=student_ids,
    )



@router.post('/{id}/add_student', response_model=AddStudentResponse)
async def add_student_into_group(
    id: int,
    students: AddStudentRequest,    
    session: SessionDep,
    user = Depends(get_current_user),
) -> AddStudentResponse:
    group = await session.get(Group, id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    result = await session.execute(
        select(group_students).where(
            group_students.c.group_id == id,
            group_students.c.student_id == students.student_id,
        )
    )
    if result.first():
        raise HTTPException(status_code=400, detail="Student already in group")

    await session.execute(
        insert(group_students).values(group_id=id, student_id=students.student_id)
    )
    await session.commit()

    return AddStudentResponse(
        message="Student added successfully",
        group_id=id,
        student_id=students.student_id,
    )

@router.get("/by-student/{student_id}", response_model=GroupRead)
async def get_group_by_student(student_id: int, session: SessionDep, user=Depends(get_current_user)) -> GroupRead:
    """
    Возвращает группу, в которой состоит студент с данным ID.
    (с подробным логированием для отладки)
    """
    logging.info(f"Получен запрос на поиск группы для студента с ID: {student_id}")

    # 1. Ищем связь student -> group в таблице group_students
    logging.info(f"Шаг 1: Поиск связи в 'group_students' для student_id={student_id}...")
    result = await session.execute(
        select(group_students.c.group_id)
        .where(group_students.c.student_id == student_id)
    )
    row = result.first()

    if not row:
        # Эта ошибка означает, что в связующей таблице нет записи для этого студента
        logging.warning(f"Связь для student_id={student_id} НЕ НАЙДЕНА. Отправка ответа 404.")
        raise HTTPException(status_code=404, detail="Group not found for this student")

    group_id = row[0]
    logging.info(f"Связь найдена! Студент {student_id} принадлежит группе с ID: {group_id}")

    # 2. Получаем данные самой группы по найденному group_id
    logging.info(f"Шаг 2: Поиск группы в таблице 'Group' по group_id={group_id}...")
    group = await session.get(Group, group_id)
    
    if not group:
        # Эта ошибка указывает на рассинхронизацию данных:
        # связь есть, а самой группы уже нет.
        logging.error(
            f"РАССИНХРОНИЗАЦИЯ ДАННЫХ! Группа с ID={group_id} не найдена, "
            f"хотя на нее есть ссылка от студента {student_id}. Отправка ответа 404."
        )
        raise HTTPException(status_code=404, detail="Group not found")

    logging.info(f"Группа с ID={group_id} успешно найдена. Название: '{group.name}'")

    # 3. Получаем всех студентов этой группы
    logging.info(f"Шаг 3: Поиск всех студентов для группы с ID={group_id}...")
    result = await session.execute(
        select(group_students.c.student_id).where(group_students.c.group_id == group_id)
    )
    student_ids = [r[0] for r in result.fetchall()]
    logging.info(f"Найдено студентов в группе: {len(student_ids)}. IDs: {student_ids}")

    # 4. Возвращаем Pydantic-модель
    logging.info(f"Формирование и отправка успешного ответа для студента {student_id}.")
    return GroupRead(
        id=group.id,
        name=group.name,
        manager_id=group.manager_id,
        created_by=group.created_by,
        created_at=group.created_at,
        updated_at=group.updated_at,
        student_ids=student_ids,
    )


# - `POST /groups/` — создать группу (админ/преподаватель)  
# - `GET /groups/` — список групп  
# - `GET /groups/{id}` — детали группы  
# - `POST /groups/{id}/add_student` — добавить студента в группу  