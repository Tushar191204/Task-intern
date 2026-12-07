from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


Priority = Literal["Low", "Medium", "High"]
TaskStatus = Literal["Pending", "In Progress", "Completed"]
StorageType = Literal["MongoDB", "PostgreSQL", "Both"]


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=5000)
    priority: Priority = "Medium"
    status: TaskStatus = "Pending"
    due_date: datetime | None = None
    storage_type: StorageType


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    priority: Priority | None = None
    status: TaskStatus | None = None
    due_date: datetime | None = None


class TaskResponse(BaseModel):
    id: UUID
    title: str
    description: str
    priority: str
    status: str
    due_date: datetime | None = None
    storage_type: str
    created_at: datetime
    updated_at: datetime
