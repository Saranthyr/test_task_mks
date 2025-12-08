from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from schemas.models import Task, Status, Priority
from schemas.pydantic_models import TaskSearchModel
from interfaces.db.table import TableInterface

class TaskRepository(TableInterface):
    def __init__(self, *, session: AsyncSession) -> None:
        self._session = session
        super().__init__()

    async def update(self, *, id: UUID, values: dict[str, Any]):
        await self._session.execute(
            update(Task).where(Task.id == id).values(values)
        )
        return 0

    async def read_status(
        self,
        *,
        id: UUID
    ):
        res = await self._session.execute(
            select(Status.name).join(Task.status).where(Task.id == id)
        )
        return res.scalar_one_or_none()
