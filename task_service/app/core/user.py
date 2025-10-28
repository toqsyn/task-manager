import httpx
from fastapi import Header, HTTPException, Depends

AUTH_URL = "http://auth-service:8000/users/me"
AUTH_SERVICE_URL = "http://auth-service:8000"


# ✅ Получаем текущего пользователя
async def get_current_user(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="No Bearer token")

    token = authorization.split()[1]

    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(
                AUTH_URL,
                headers={"Authorization": f"Bearer {token}"}
            )
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Auth service unavailable")

    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user_data = resp.json()
    user_data["token"] = token  # Add token explicitly
    return user_data
    # return resp.json()


# получение пользователя по ID
async def get_user_by_id(user_id: int, token: str) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{AUTH_SERVICE_URL}/users/{user_id}", headers=headers)
    
    if resp.status_code == 404:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    if resp.status_code != 200:
        raise HTTPException(status_code=400, detail="Failed to fetch user from auth-service")
    
    return resp.json()


# проверка, что пользователь — студент
async def ensure_student(student_id: int, token: str):
    user = await get_user_by_id(student_id, token)
    if user.get("role") != "student":
        raise HTTPException(status_code=400, detail=f"User {student_id} is not a student")
    return user