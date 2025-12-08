from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from schemas.models import Task, Status, Priority
from schemas.pydantic_models import TaskSearchModel
from interfaces.db.table import TableInterface
from interfaces.db.query_builder import TaskQueryBuilder, STATUS_ID


class TaskRepository(TableInterface):
    def __init__(self, *, session: AsyncSession) -> None:
        self._session = session
        self._builder = TaskQueryBuilder()
        super().__init__()

    async def create(
        self, *, name: str, description: str | None, priority: int, status: int
    ):
        _id = uuid4()
        _task = Task(
            id=_id,
            name=name,
            description=description,
            priority_id=priority,
            status_id=status,
        )
        self._session.add(_task)
        return _id

    async def read(self, *, id: UUID):
        _task = await self._session.execute(
            select(
                Task.id,
                Task.name,
                Task.description,
                Priority.name.label("priority"),
                Status.name.label("status"),
                Task.created_at,
                Task.started_at,
                Task.finished_at,
                Task.result,
                Task.exceptions,
            )
            .join(Task.priority)
            .join(Task.status)
            .where(Task.id == id)
        )
        return _task.mappings().one_or_none()

    async def update(self, *, id: UUID, values: dict[str, Any]):
        await self._session.execute(update(Task).where(Task.id == id).values(values))
        return 0

    async def read_all(self, *, params: TaskSearchModel):
        stmt = self._builder.build(params)
        from sqlalchemy.dialects import postgresql

        print(
            stmt.compile(
                dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
            )
        )
        print(stmt.compile(compile_kwargs={"render_postcompile": True}).params)
        result = await self._session.execute(stmt)
        tasks = result.mappings().all()
        return tasks

    async def delete(self, *, id: UUID):
        await self._session.execute(
            update(Task)
            .where(Task.id == id)
            .values({"status_id": STATUS_ID["CANCELLED"]})
        )

    async def read_status(self, *, id: UUID):
        res = await self._session.execute(
            select(Status.name).join(Task.status).where(Task.id == id)
        )
        return res.mappings().one_or_none()
