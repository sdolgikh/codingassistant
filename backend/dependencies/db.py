from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from backend.dashboard.config import AppConfig


config = AppConfig.from_settings()
engine = create_async_engine(config.DATABASE_URL, pool_pre_ping=True)
SessionFactory = async_sessionmaker(engine, expire_on_commit=False)


async def get_main_db_session() -> AsyncIterator[AsyncSession]:
    async with SessionFactory() as session:
        yield session


RequireMainDBSession = Annotated[
    AsyncSession,
    Depends(get_main_db_session),
]
