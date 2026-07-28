from enum import Enum
from datetime import date, datetime
from pydantic import BaseModel, Field, field_validator, model_validator

def get_next_id():
    i = 1
    while True:
        yield i
        i += 1

task_counter = get_next_id()


def get_task_counter():
    return next(task_counter)


class Status(str, Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    IN_REVIEW = "IN_REVIEW"
    DONE = "DONE"


class Priority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class DueDateValidatorMixin:
    @field_validator('due_date')
    @classmethod
    def validate_due_date(cls, value: date | None) -> date:
        if value is not None and value < date.today():
            raise ValueError("Due date cannot be less than current date")
        return value


class TitleValidatorMixin:
    @field_validator('title')
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Title cannot be empty")
        return value


class TaskBase(BaseModel, DueDateValidatorMixin, TitleValidatorMixin):
    title: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, min_length=5)
    status: Status = Status.TODO.value
    priority: Priority = Priority.LOW.value
    due_date: date | None = None

    @model_validator(mode="after")
    def validate_status_priority(self):
        if self.priority.value in [Priority.URGENT, Priority.HIGH] and self.due_date is None:
            raise ValueError("Due date cannot be empty if Priority is URGENT or HIGH")
        return self


class TaskCreate(TaskBase):
    pass


class TaskUpdate(TaskBase, DueDateValidatorMixin, TitleValidatorMixin):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    status: Status | None = None
    priority: Priority | None = None
    due_date: date | None = None


class TaskDB(TaskBase):
    id: int = Field(default_factory=get_task_counter)
    version: int = 1
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime | None = None
    is_deleted: bool = False


class TaskRead(TaskDB):
    pass

