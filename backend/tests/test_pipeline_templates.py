import asyncio
from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError

from backend.dashboard.routers.pipeline_templates import create_pipeline_template
from backend.dashboard.schemas import PipelineTemplateCreate


def run(coroutine):
    return asyncio.run(coroutine)


class FakeSession:
    def __init__(self) -> None:
        self.added = []
        self.commit = AsyncMock()
        self.refresh = AsyncMock()

    def add(self, template) -> None:
        self.added.append(template)


def test_create_pipeline_template_creates_and_persists_template():
    payload = PipelineTemplateCreate(
        name="Release pipeline",
        description="Build and deploy",
        graph={"nodes": [{"id": "build"}], "edges": []},
    )
    session = FakeSession()

    template = run(create_pipeline_template(payload, session))

    assert template in session.added
    assert template.name == "Release pipeline"
    assert template.description == "Build and deploy"
    assert template.graph == {"nodes": [{"id": "build"}], "edges": []}
    session.commit.assert_awaited_once_with()
    session.refresh.assert_awaited_once_with(template)


def test_create_pipeline_template_allows_null_description():
    payload = PipelineTemplateCreate(
        name="Simple pipeline",
        description=None,
        graph={"nodes": [], "edges": []},
    )
    session = FakeSession()

    template = run(create_pipeline_template(payload, session))

    assert template.description is None


def test_create_pipeline_template_route_has_201_status_code():
    from backend.dashboard.routers.pipeline_templates import router

    route = next(
        route
        for route in router.routes
        if getattr(route, "path", None) == "/pipeline-templates"
        and "POST" in route.methods
    )

    assert route.status_code == 201


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", ""),
        ("name", "x" * 256),
        ("graph", None),
    ],
)
def test_create_pipeline_template_rejects_invalid_required_fields(field, value):
    payload = {
        "name": "Valid name",
        "graph": {"nodes": [], "edges": []},
    }
    payload[field] = value

    with pytest.raises(ValidationError):
        PipelineTemplateCreate.model_validate(payload)


def test_create_pipeline_template_requires_name_and_graph():
    with pytest.raises(ValidationError):
        PipelineTemplateCreate.model_validate(
            {"description": "missing fields"})


def test_create_pipeline_template_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        PipelineTemplateCreate.model_validate(
            {
                "name": "Valid name",
                "graph": {},
                "unexpected": True,
            }
        )
