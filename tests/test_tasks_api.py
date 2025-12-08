import os
from uuid import UUID

import httpx
import pytest

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5000/api")
HTTP_TIMEOUT = httpx.Timeout(10.0, connect=5.0)


@pytest.mark.asyncio
async def test_create_and_get_info_status():
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=HTTP_TIMEOUT) as client:
        try:
            resp = await client.post(
                "/v1/tasks/", params={"name": "task1", "priority": "HIGH"}
            )
            assert resp.status_code == 200
            task_id = UUID(resp.json()["message"])

            info = await client.get(f"/v1/tasks/{task_id}")
            assert info.status_code == 200
        except httpx.TimeoutException as exc:
            pytest.fail(f"API timed out: {exc}")


@pytest.mark.asyncio
async def test_list_tasks_status():
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=HTTP_TIMEOUT) as client:
        try:
            resp = await client.get(
                "/v1/tasks/",
                params={
                    "sort_by": "created_at",
                    "sort_dir": "asc",
                    "per_page": 10,
                    "page": 1,
                },
            )
            assert resp.status_code == 200
        except httpx.TimeoutException as exc:
            pytest.fail(f"API timed out: {exc}")


@pytest.mark.asyncio
async def test_cancel_task_status():
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=HTTP_TIMEOUT) as client:
        try:
            create = await client.post(
                "/v1/tasks/", params={"name": "task2", "priority": "HIGH"}
            )
            assert create.status_code == 200
            task_id = UUID(create.json()["message"])

            res = await client.delete(f"/v1/tasks/{task_id}")
            assert res.status_code == 200
        except httpx.TimeoutException as exc:
            pytest.fail(f"API timed out: {exc}")


@pytest.mark.asyncio
async def test_get_status_endpoint_status():
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=HTTP_TIMEOUT) as client:
        try:
            create = await client.post(
                "/v1/tasks/", params={"name": "task3", "priority": "HIGH"}
            )
            assert create.status_code == 200
            task_id = UUID(create.json()["message"])

            resp = await client.get(f"/v1/tasks/{task_id}/status")
            assert resp.status_code == 200
        except httpx.TimeoutException as exc:
            pytest.fail(f"API timed out: {exc}")
