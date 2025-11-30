

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class TaskBase(BaseModel):
    title: str = Field(..., example="Buy groceries")
    description: Optional[str] = Field(None, example="Milk, eggs, bread")
    status: str = Field("todo", example="todo")  # todo, in_progress, done


class TaskCreate(TaskBase):
    """Schema used when creating a new task."""
    pass


class TaskUpdate(BaseModel):
    """Schema used for updating an existing task (partial update)."""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


class Task(TaskBase):
    """Schema returned in responses."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
