from contextlib import asynccontextmanager
import os
from aio_pika import connect_robust


@asynccontextmanager
async def rmq_conn():
    async with await connect_robust(os.environ["RABBITMQ_URL"]) as conn:
        yield await conn.channel()
