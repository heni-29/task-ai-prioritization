from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class TaskCreate(BaseModel):
    team_id: UUID
    title: str
    description: Optional[str] = None
    status: Optional[str] = "todo"
    deadline: Optional[datetime] = None
    assigned_to: Optional[UUID] = None


class TaskResponse(BaseModel):
    id: UUID
    team_id: UUID
    title: str
    description: Optional[str]
    status: str
    deadline: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # SQLAlchemy → Pydantic

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    deadline: Optional[datetime] = None
    assigned_to: Optional[UUID] = None
