import os
from collections.abc import AsyncIterator
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from DATABASE.tables import Base


load_dotenv(Path(__file__).resolve().parent.parent / ".env")

database_url = os.getenv("DATABASE_URL")
if not database_url:
    raise RuntimeError("DATABASE_URL must be set in the environment or .env file")

engine = create_async_engine(database_url,connect_args={"statement_cache_size": 0}, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(engine,  expire_on_commit=False)


async def get_db() -> AsyncIterator[AsyncSession]:
    async with AsyncSessionLocal() as session:
        yield session


async def create_tables() -> None:
    async with engine.begin() as connection:
        print('db created')
        await connection.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    await engine.dispose()



import asyncio

if __name__ == '__main__':
    async def main():
        await create_tables()
        print('create tables')

        
    asyncio.run(main())       