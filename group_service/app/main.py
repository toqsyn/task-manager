from fastapi import FastAPI
from app.api.endpoints.group import router

app = FastAPI()
app.include_router(router)