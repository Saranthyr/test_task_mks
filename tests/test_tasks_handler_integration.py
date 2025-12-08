import os
import asyncio
from uuid import UUID

import httpx
import pytest

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5000/api")
HTTP_TIMEOUT = httpx.Timeout(10.0, connect=5.0)


@pytest.mark.asyncio
async def test_task_lifecycle_status_polling():
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=HTTP_TIMEOUT) as client:
        try:
            create = await client.post(
                "/v1/tasks/", params={"name": "int-task", "priority": "HIGH"}
            )
        except httpx.TimeoutException as exc:
            pytest.fail(f"API timed out: {exc}")
        except httpx.HTTPError:
            pytest.skip("API unavailable")
        assert create.status_code == 200
        task_id = UUID(create.json()["message"])

        final_status = None
        for _ in range(10):
            try:
                resp = await client.get(f"/v1/tasks/{task_id}/status")
            except httpx.TimeoutException as exc:
                pytest.fail(f"API timed out: {exc}")
            if resp.status_code != 200:
                await asyncio.sleep(0.5)
                continue
            body = resp.json()
            status_val = (
                body
                if isinstance(body, str)
                else body.get("status") or body.get("name")
            )
            final_status = status_val
            if status_val not in ("NEW", "PENDING"):
                break
            await asyncio.sleep(0.5)

        assert final_status is not None
        assert final_status in (
            "NEW",
            "PENDING",
            "IN_PROGRESS",
            "COMPLETED",
            "FAILED",
            "CANCELLED",
        )
