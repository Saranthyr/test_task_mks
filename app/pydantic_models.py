from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class PriorityEnum(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class TaskCreateModel(BaseModel):
    name: str
    description: Optional[str] = None
    priority: PriorityEnum = Field(...)
