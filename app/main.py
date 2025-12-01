from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from sqlalchemy import select

from connections import sessionmaker
from api_router import api_router
from models import Priority, Status


@asynccontextmanager
async def lifespan(app):
    async with sessionmaker() as session:
        pr_data = (
            await session.execute(
                select(Priority.id, Priority.name).order_by(Priority.id)
            )
        ).all()
        st_data = (
            await session.execute(select(Status.id, Status.name).order_by(Status.id))
        ).all()
    app.state.priority_names = [name for _, name in pr_data]

    app.state.priority_id = {name: pr_id for pr_id, name in pr_data}
    app.state.status_id = {name: st_id for st_id, name in st_data}
    yield


app = FastAPI(title="Test task API", version="1.0.0", lifespan=lifespan)
app.include_router(api_router)
