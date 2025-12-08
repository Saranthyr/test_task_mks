from uuid import UUID

from aio_pika import RobustChannel
from fastapi import Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from interfaces.db.query_builder import PRIORITY_ID, STATUS_ID
from repositories.db.connection import get_sql_session
from repositories.db.tasks import TaskRepository
from repositories.rmq.connections import rmq_conn
from repositories.rmq.message import MessageRepository
from schemas.pydantic_models import TaskCreateModel, TaskSearchModel


class TaskService:
    def __init__(
        self,
        *,
        tasks_repo: TaskRepository,
        messages_repo: MessageRepository,
        status_map: dict[str, int],
        priority_map: dict[str, int],
    ) -> None:
        self._tasks_repo = tasks_repo
        self._messages_repo = messages_repo
        self._status_map = status_map
        self._priority_map = priority_map

    async def create_task(self, *, payload: TaskCreateModel) -> UUID:
        priority_id = self._priority_map.get(payload.priority.value)
        if priority_id is None:
            raise HTTPException(status_code=422, detail="Incorrect priority")

        task_id = await self._tasks_repo.create(
            name=payload.name,
            description=payload.description,
            priority=priority_id,
            status=self._status_map["NEW"],
        )

        await self._tasks_repo._session.commit()

        await self._tasks_repo.update(
            id=task_id, values={"status_id": self._status_map["PENDING"]}
        )
        await self._tasks_repo._session.commit()

        await self._messages_repo.send(
            payload={"task_id": str(task_id)}, priority=priority_id
        )

        return task_id

    async def search_tasks(self, *, params: TaskSearchModel):
        return await self._tasks_repo.read_all(params=params)

    async def cancel_task(self, *, task_id: UUID):
        await self._tasks_repo.update(
            id=task_id, values={"status_id": self._status_map["CANCELLED"]}
        )
        return 0

    async def get_task_status(self, *, task_id: UUID):
        return await self._tasks_repo.read_status(id=task_id)
    
    async def read_task(
        self, *, task_id: UUID
    ):
        return await self._tasks_repo.read(id=task_id)


async def get_task_service(
    request: Request,
    session: AsyncSession = Depends(get_sql_session),
    channel: RobustChannel = Depends(rmq_conn),
) -> TaskService:
    tasks_repo = TaskRepository(session=session)
    messages_repo = MessageRepository(channel=channel, max_priority=len(PRIORITY_ID.keys()))
    return TaskService(
        tasks_repo=tasks_repo,
        messages_repo=messages_repo,
        status_map=STATUS_ID,
        priority_map=PRIORITY_ID,
    )
