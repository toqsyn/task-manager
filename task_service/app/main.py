from fastapi import FastAPI
from fastapi import APIRouter
from app.api.endpoints.task import router


app = FastAPI()
app.include_router(router)