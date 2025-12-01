from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from aio_pika import connect_robust

eng = create_async_engine("postgresql+psycopg://postgres:postgres@db:5432/postgres")
sessionmaker = async_sessionmaker(eng)


async def rmq_conn():
    return await connect_robust("amqp://admin:admin@broker/")
