from typing import Annotated
from uuid import UUID

from http import HTTPStatus
from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse

from schemas.pydantic_models import TaskCreateModel, TaskSearchModel
from services.tasks import TaskService, get_task_service

tasks_router = APIRouter(prefix="/tasks")


@tasks_router.post("/")
async def create_task(
    params: Annotated[TaskCreateModel, Query()],
    service: TaskService = Depends(get_task_service),
) -> JSONResponse:
    task_id = await service.create_task(payload=params)
    return JSONResponse({"message": str(task_id)}, status_code=HTTPStatus.OK)


@tasks_router.get("/")
async def get_tasks(
    params: Annotated[TaskSearchModel, Depends()],
    service: TaskService = Depends(get_task_service),
):
    return await service.search_tasks(params=params)


@tasks_router.delete("/{task_id}")
async def cancel_task(
    task_id: UUID, service: TaskService = Depends(get_task_service)
):
    res = await service.cancel_task(task_id=task_id)
    return {"message": res}


@tasks_router.get("/{task_id}")
async def get_task_info(
    task_id: UUID, service: TaskService = Depends(get_task_service)
):
    return await service.read_task(task_id=task_id)


@tasks_router.get("/{task_id}/status")
async def get_task_status(
    task_id: UUID, service: TaskService = Depends(get_task_service)
):
    status = await service.get_task_status(task_id=task_id)
    return status
