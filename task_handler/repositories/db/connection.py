from contextlib import asynccontextmanager
import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

eng = create_async_engine('postgresql+psycopg://postgres:postgres@db:5432/postgres', echo="debug")
sessionmaker = async_sessionmaker(eng)

async def get_sql_session():
    async with sessionmaker() as session:
        try:
            yield session
            await session.commit()
        except:
            await session.rollback()
            raise
        
@asynccontextmanager
async def get_session_scope():
    async with sessionmaker() as session:
        yield session
        await session.commit()
