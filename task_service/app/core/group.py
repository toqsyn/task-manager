import httpx
from fastapi import HTTPException
from .user import get_current_user

GROUP_SERVICE_URL = "http://group-service:8000"


async def get_group_by_student(student_id: int, token: str) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{GROUP_SERVICE_URL}/groups/by-student/{student_id}", headers=headers)
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Group service unavailable")

    if resp.status_code != 200:
        raise HTTPException(
            status_code=404,
            detail=f"Group for student {student_id} not found",
        )

    return resp.json()
