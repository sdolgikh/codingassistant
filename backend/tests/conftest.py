from collections.abc import AsyncIterator
from datetime import UTC, datetime
from uuid import uuid4

import pytest
from httpx2 import ASGITransport, AsyncClient

from backend.dashboard.app import app
from backend.dependencies.db import get_main_db_session
from backend.models import PipelineTemplate


class FakeSession:
    def add(self, _: PipelineTemplate) -> None:
        pass

    async def commit(self) -> None:
        pass

    async def refresh(self, instance: PipelineTemplate) -> None:
        now = datetime.now(UTC)
        instance.id = uuid4()
        instance.created_at = now
        instance.updated_at = now


async def override_main_db_session() -> AsyncIterator[FakeSession]:
    yield FakeSession()


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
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
