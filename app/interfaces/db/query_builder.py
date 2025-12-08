from sqlalchemy import select, func, asc, desc, case
from sqlalchemy.sql import Select
from sqlalchemy.sql.expression import nulls_last

from schemas.models import Task, Status, Priority
from schemas.pydantic_models import TaskSearchModel
from schemas.additional_schemas import SortingKeyEnum, SortingDirectionEnum


STATUS_ID = {
    "NEW": 1, "PENDING": 2, "IN_PROGRESS": 3,
    "COMPLETED": 4, "FAILED": 5, "CANCELLED": 6,
}
PRIORITY_ID = {"HIGH": 1, "MEDIUM": 2, "LOW": 3}

class TaskQueryBuilder:
    @staticmethod
    def _has_text(col):
        return col.is_not(None) & (func.length(func.trim(col)) > 0)
    
    def build(self, p: TaskSearchModel) -> Select:
        stmt = select(Task.id,
                      Task.name,
                      Task.description,
                      Status.name.label("status"),
                      Priority.name.label("priority"),
                      Task.created_at,
                      Task.started_at,
                      Task.finished_at,
                      Task.result,
                      Task.exceptions)

        if p.name:
            stmt = stmt.where(Task.name.ilike(f"%{p.name}%"))

        if p.status is not None:
            stmt = stmt.join(Task.status).where(Status.name == p.status.value)

        if p.priority is not None:
            stmt = stmt.join(Task.priority).where(Priority.name == p.priority.value)

        if p.exceptions is not None:
            expr = self._has_text(Task.exceptions)
            stmt = stmt.where(expr if p.exceptions else ~expr)

        if p.result is not None:
            expr = self._has_text(Task.result)
            stmt = stmt.where(expr if p.result else ~expr)
            
        if p.sort_by == SortingKeyEnum.status and p.status is None:
            stmt = stmt.join(Task.status)
        if p.sort_by == SortingKeyEnum.priority and p.priority is None:
            stmt = stmt.join(Task.priority)

        sort_expr = {
            SortingKeyEnum.created_at: Task.created_at,
            SortingKeyEnum.finished_at: Task.finished_at,
            SortingKeyEnum.exceptions: self._has_text(Task.exceptions),
            SortingKeyEnum.result: self._has_text(Task.result),
            SortingKeyEnum.status: case(STATUS_ID, value=Status.name),
            SortingKeyEnum.priority: case(PRIORITY_ID, value=Priority.name),
        }[p.sort_by]

        order = desc(sort_expr) if p.sort_dir == SortingDirectionEnum.desc else asc(sort_expr)

        if p.sort_by == SortingKeyEnum.finished_at:
            order = nulls_last(order)

        stmt = stmt.order_by(order, Task.id)

        offset = (p.page - 1) * p.per_page
        stmt = stmt.limit(p.per_page).offset(offset)

        return stmt