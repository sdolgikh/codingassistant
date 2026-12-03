import pytest
from httpx2 import AsyncClient

from backend.dashboard.app import app
from backend.models import Pipeline, PipelineTemplate


@pytest.mark.anyio
async def test_list_pipelines_returns_existing_pipelines(
    client: AsyncClient,
    pipeline_test_data: tuple[PipelineTemplate, Pipeline],
) -> None:
    _, pipeline = pipeline_test_data

    response = await client.get(app.url_path_for("list_pipelines"))

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == str(pipeline.id)
    assert body[0]["template_id"] == str(pipeline.template_id)
    assert body[0]["request"] == pipeline.request
    assert body[0]["status"] == pipeline.status.value
    assert body[0]["created_at"]
    assert body[0]["updated_at"]


@pytest.mark.anyio
async def test_get_pipeline_returns_requested_pipeline(
    client: AsyncClient,
    pipeline_test_data: tuple[PipelineTemplate, Pipeline],
) -> None:
    _, pipeline = pipeline_test_data

    response = await client.get(
        app.url_path_for("get_pipeline", pipeline_id=str(pipeline.id))
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(pipeline.id)
    assert body["template_id"] == str(pipeline.template_id)
    assert body["request"] == pipeline.request
    assert body["status"] == pipeline.status.value
    assert body["created_at"]
    assert body["updated_at"]
