from typing import Annotated
from uuid import UUID, uuid4

from http import HTTPStatus
import aio_pika
from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse
import pendulum
from sqlalchemy import select, update

from pydantic_models import TaskCreateModel
from connections import sessionmaker, rmq_conn
from models import Priority, Status, Task

tasks_router = APIRouter(prefix="/tasks")


@tasks_router.post("/")
async def create_task(
    body: Annotated[TaskCreateModel, Query()], request: Request
) -> JSONResponse:
    pr_id = request.app.state.priority_id.get(body.priority, None)
    if pr_id is None:
        return JSONResponse(
            {
                "message": "Incorrect priority",
            },
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
        )
    _id = uuid4()
    task = Task(
        id=_id,
        name=body.name,
        description=body.description,
        priority_id=pr_id,
        status_id=request.app.state.status_id["NEW"],
        created_at=pendulum.now(),
    )
    async with sessionmaker() as session:
        session.add(task)
        await session.commit()

    async with await rmq_conn() as conn:
        routing_key = "test"
        channel = await conn.channel()

        await channel.default_exchange.publish(
            aio_pika.message.Message(body=f"{_id}".encode()), routing_key=routing_key
        )
    return JSONResponse(
        {
            "message": str(_id),
        },
        status_code=HTTPStatus.OK,
    )


@tasks_router.get("/")
async def get_tasks():
    pass


@tasks_router.delete("/{task_id}")
async def cancel_task(task_id: UUID, request: Request):
    print(request.app.state.status_id)
    async with sessionmaker() as session:
        await session.execute(
            update(Task)
            .where(Task.id == task_id)
            .values(status_id=request.app.state.status_id["CANCELLED"])
        )
        await session.commit()
        res = (
            await session.execute(
                select(Status.name).join(Task.status).where(Task.id == task_id)
            )
        ).scalar_one_or_none()
    return {"message": res}


@tasks_router.get("/{task_id}")
async def get_task_info(task_id: UUID):
    async with sessionmaker() as session:
        task_info = (
            await session.execute(
                select(
                    Task.id,
                    Task.name,
                    Task.description,
                    Status.name.label("status"),
                    Priority.name.label("priority"),
                    Task.created_at,
                    Task.started_at,
                    Task.finished_at,
                    Task.result,
                    Task.exceptions,
                )
                .join(Task.status)
                .join(Task.priority)
                .where(Task.id == task_id)
            )
        ).one_or_none()
    return (
        task_info._asdict() if task_info is not None else {"message": "Task not found"}
    )


@tasks_router.get("/{task_id}/status")
async def get_task_status(task_id: UUID):
    async with sessionmaker() as session:
        status = (
            await session.execute(
                select(Status.name).join(Task.status).where(Task.id == task_id)
            )
        ).scalar_one_or_none()
        print(status)
    return {"status": status}
