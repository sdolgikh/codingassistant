from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession


async def get_main_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    session_maker = getattr(request.app.state, "main_db_session_maker", None)
    if session_maker is None:
        raise RuntimeError(
            "Main DB session maker has not been initialized by the app lifespan"
        )

    async with session_maker() as session:
        yield session


RequireMainDBSession = Annotated[
    AsyncSession,
    Depends(get_main_db_session),
]
