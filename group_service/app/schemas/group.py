from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel


class GroupBase(BaseModel):
    name: str
    manager_id: int  # user_id из auth-service


class GroupCreate(GroupBase):
    pass

class AddStudentResponse(BaseModel):
    message: str
    group_id: int
    student_id: int
    
class AddStudentRequest(BaseModel):
    student_id: int


class GroupCreateWithStudents(GroupBase):
    student_ids: Optional[List[int]] = []  # список user_id студентов при создании


class GroupUpdate(BaseModel):
    name: Optional[str] = None
    manager_id: Optional[int] = None
    # student_ids: Optional[List[int]] = None


class GroupRead(GroupBase):
    id: int
    student_ids: Optional[List[int]] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
    

class GroupReadStudents(GroupBase):
    id: int
    student_ids: List[int] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True