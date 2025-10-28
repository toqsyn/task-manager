import httpx
from fastapi import Header, HTTPException

AUTH_URL = "http://auth-service:8000/users/me"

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

    return resp.json()

AUTH_SERVICE_URL = "http://auth-service:8000"

async def get_user_by_id(user_id: int) -> dict:
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{AUTH_SERVICE_URL}/users/{user_id}")
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Auth service unavailable")

    if resp.status_code == 404:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")

    if resp.status_code != 200:
        raise HTTPException(status_code=400, detail="Failed to fetch user from auth-service")

    return resp.json()