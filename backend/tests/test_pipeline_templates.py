from uuid import UUID

import pytest
from httpx2 import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.dashboard.app import app
from backend.models import PipelineTemplate


@pytest.fixture
def template_payload() -> dict[str, object]:
    return {
        "name": "Release pipeline",
        "description": "Build and deploy",
        "graph": {"nodes": [{"id": "build"}], "edges": []},
    }


@pytest.mark.anyio
async def test_create_pipeline_template_returns_created_template(
    client: AsyncClient,
    db_session: AsyncSession,
    template_payload: dict[str, object],
) -> None:
    response = await client.post(
        app.url_path_for("create_pipeline_template"),
        json=template_payload,
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == template_payload["name"]
    assert body["description"] == template_payload["description"]
    assert body["graph"] == template_payload["graph"]
    assert body["id"]
    assert body["created_at"]
    assert body["updated_at"]

    stored_template = await db_session.scalar(
        select(PipelineTemplate).where(
            PipelineTemplate.id == UUID(body["id"])
        )
    )
    assert stored_template is not None
    assert stored_template.name == template_payload["name"]


@pytest.mark.anyio
async def test_create_pipeline_template_allows_null_description(
    client: AsyncClient,
) -> None:
    response = await client.post(
        app.url_path_for("create_pipeline_template"),
        json={
            "name": "Simple pipeline",
            "description": None,
            "graph": {"nodes": [], "edges": []},
        },
    )

    assert response.status_code == 201
    assert response.json()["description"] is None


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", ""),
        ("name", "x" * 256),
        ("graph", None),
    ],
)
@pytest.mark.anyio
async def test_create_pipeline_template_rejects_invalid_required_fields(
    client: AsyncClient,
    template_payload: dict[str, object],
    field: str,
    value: object,
) -> None:
    payload = {**template_payload, field: value}

    response = await client.post(
        app.url_path_for("create_pipeline_template"),
        json=payload,
    )

    assert response.status_code == 422


@pytest.mark.anyio
async def test_create_pipeline_template_requires_name_and_graph(
    client: AsyncClient,
) -> None:
    response = await client.post(
        app.url_path_for("create_pipeline_template"),
        json={"description": "missing fields"},
    )

    assert response.status_code == 422


@pytest.mark.anyio
async def test_create_pipeline_template_rejects_unknown_fields(
    client: AsyncClient,
    template_payload: dict[str, object],
) -> None:
    payload = {**template_payload, "unexpected": True}

    response = await client.post(
        app.url_path_for("create_pipeline_template"),
        json=payload,
    )

    assert response.status_code == 422
