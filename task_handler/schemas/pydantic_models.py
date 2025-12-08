from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field
from sqlalchemy.orm import InstrumentedAttribute
from sqlalchemy import case, Case, literal, func

from schemas.additional_schemas import (
    PriorityEnum,
    StatusEnum,
    SortingDirectionEnum,
    SortingKeyEnum,
)


class TaskCreateModel(BaseModel):
    name: str
    description: Optional[str] = None
    priority: PriorityEnum = Field(...)


class TaskSearchModel(BaseModel):
    name: Optional[str] = None
    status: Optional[StatusEnum] = None
    priority: Optional[PriorityEnum] = None
    exceptions: Optional[bool] = None
    result: Optional[bool] = None
    sort_by: SortingKeyEnum = Field(...)
    sort_dir: SortingDirectionEnum = Field(...)
    per_page: int = Field(gt=0)
    page: int = Field(gt=0)
