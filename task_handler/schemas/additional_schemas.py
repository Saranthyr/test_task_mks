from enum import Enum

from sqlalchemy import Case, case
from sqlalchemy.orm import InstrumentedAttribute

from schemas.models import Priority, Status, Task


class PriorityEnum(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    
class StatusEnum(str, Enum):
    NEW = "NEW"
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

class SortingDirectionEnum(str, Enum):
    asc = "asc"
    desc = "desc"
    
class SortingKeyEnum(str, Enum):
    status = "status"
    priority = "priority"
    created_at = "created_at"
    finished_at = "finished_at"
    result = "result"
    exceptions = "exceptions"

STATUS = {
    StatusEnum.NEW.value: 1,
    StatusEnum.PENDING.value: 2,
    StatusEnum.IN_PROGRESS.value: 3,
    StatusEnum.COMPLETED.value: 4,
    StatusEnum.FAILED.value: 5,
    StatusEnum.CANCELLED.value: 6,
}

PRIORITY = {
    PriorityEnum.HIGH.value: 1,
    PriorityEnum.MEDIUM.value: 2,
    PriorityEnum.LOW.value: 3,
}    
