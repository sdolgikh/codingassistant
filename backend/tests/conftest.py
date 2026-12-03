import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from httpx2 import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from backend.dashboard.app import app
from backend.dashboard.config import AppConfig
from backend.dependencies.db import get_main_db_session
from backend.models import Pipeline, PipelineTemplate

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
async def test_engine() -> AsyncIterator[AsyncEngine]:
    settings = AppConfig.test_settings()
    engine = create_async_engine(
        settings.DATABASE_URL,
        isolation_level="SERIALIZABLE",
    )

    try:
        async with engine.begin() as connection:
            await connection.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
            await connection.execute(text("CREATE SCHEMA public"))

        alembic_config = Config(str(PROJECT_ROOT / "alembic.ini"))
        alembic_config.attributes["database_url"] = settings.DATABASE_URL
        await asyncio.to_thread(command.upgrade, alembic_config, "head")

        yield engine
    finally:
        await engine.dispose()


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def test_session_maker(
    test_engine: AsyncEngine,
) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(test_engine, expire_on_commit=False)


@pytest.fixture
async def db_session(
    test_session_maker: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    async with test_session_maker() as session:
        yield session


@pytest.fixture
async def pipeline_test_data(
    db_session: AsyncSession,
) -> AsyncIterator[tuple[PipelineTemplate, Pipeline]]:
    template = PipelineTemplate(
        name="Test pipeline template",
        description="Template used by API tests",
        graph={"nodes": [{"id": "build"}], "edges": []},
    )
    db_session.add(template)
    await db_session.flush()

    pipeline = Pipeline(
        template_id=template.id,
        request="Build the test project",
    )
    db_session.add(pipeline)
    await db_session.commit()

    try:
        yield template, pipeline
    finally:
        await db_session.delete(pipeline)
        await db_session.delete(template)
        await db_session.commit()


@pytest.fixture
async def client(
    test_session_maker: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncClient]:
    async def override_main_db_session() -> AsyncIterator[AsyncSession]:
        async with test_session_maker() as session:
            yield session

    app.dependency_overrides[get_main_db_session] = override_main_db_session
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_main_db_session, None)
