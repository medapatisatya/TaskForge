from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field

def get_next_id():
    i = 1
    while True:
        yield i
        i += 1

task_counter = get_next_id()
version_counter = get_next_id()

def get_task_counter():
    return next(task_counter)

def get_version_counter():
    return next(version_counter)

class Task(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str
    status: Literal["TODO", "IN_PROGRESS", "IN_REVIEW", "DONE"] = "TODO"
    priority: Literal["LOW", "MEDIUM", "HIGH", "URGENT"] = "LOW"
    due_date: date | None = None

class CreateTask(Task):
    id: int = Field(default_factory=get_task_counter)
    version: int = 1
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = None
    is_deleted: bool = False

class UpdateTask(Task):
    updated_at: datetime = Field(default_factory=datetime.now)

class ReadTask(Task):
    id: int
    version: int
    created_at: datetime
    updated_at: datetime = None
    is_deleted: bool

