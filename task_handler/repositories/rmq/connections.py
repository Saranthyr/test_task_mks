from contextlib import asynccontextmanager
from aio_pika import connect_robust

@asynccontextmanager
async def rmq_conn():
    async with await connect_robust("amqp://admin:admin@broker/") as conn:
        yield await conn.channel()
        
