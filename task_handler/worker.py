import asyncio
import json
import random
from uuid import UUID

from aio_pika.abc import AbstractIncomingMessage
import pendulum
from dotenv import load_dotenv

from repositories.db.connection import get_session_scope
from repositories.db.tasks import TaskRepository
from repositories.rmq.connections import rmq_conn
from repositories.rmq.message import MessageRepository
from schemas.additional_schemas import PRIORITY, STATUS


async def _handle_task(task_id: UUID) -> None:
    async with get_session_scope() as session:
        repo = TaskRepository(session=session)
        current_status = await repo.read_status(id=task_id)

        if current_status not in ("PENDING",):
            return

        await repo.update(
            id=task_id,
            values={
                "status_id": STATUS["IN_PROGRESS"],
                "started_at": pendulum.now("UTC"),
            },
        )

        try:
            await asyncio.sleep(5)
            if random.randint(0, 1) // 1 == 1:
                raise Exception("Simulated failure")
            await repo.update(
                id=task_id,
                values={
                    "status_id": STATUS["COMPLETED"],
                    "finished_at": pendulum.now("UTC"),
                    "result": "done",
                },
            )
        except Exception as exc:  # noqa: BLE001
            await repo.update(
                id=task_id,
                values={
                    "status_id": STATUS["FAILED"],
                    "finished_at": pendulum.now("UTC"),
                    "exceptions": str(exc),
                },
            )
            return


async def process_message(message: AbstractIncomingMessage):
    async with message.process():
        body = message.body.decode()
        try:
            task_id = UUID(json.loads(body)["task_id"])
        except Exception as exc:  # noqa: BLE001
            return
        await _handle_task(task_id)


async def main():
    async with rmq_conn() as channel:
        msg_repo = MessageRepository(channel=channel, max_priority=len(PRIORITY))
        await msg_repo.consume(callback=process_message)
        await asyncio.Future()


if __name__ == "__main__":
    load_dotenv()
    asyncio.run(main())
