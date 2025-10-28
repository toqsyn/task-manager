from app.models.task import Task
from .base import CRUDBase

class CRUDTask(CRUDBase):
    pass

Task_crud = CRUDTask(Task)
