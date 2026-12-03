from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from backend.dashboard.schemas import (
    PipelineTemplateCreate,
    PipelineTemplateRead,
    PipelineTemplateUpdate,
)
from backend.dependencies.db import RequireMainDBSession
from backend.models import Pipeline, PipelineTemplate


router = APIRouter(prefix="/pipeline-templates", tags=["Pipeline templates"])


@router.post(
    "",
    operation_id="create_pipeline_template",
    response_model=PipelineTemplateRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_pipeline_template(
    payload: PipelineTemplateCreate,
    session: RequireMainDBSession,
) -> PipelineTemplate:
    template = PipelineTemplate(**payload.model_dump())
    session.add(template)
    await session.commit()
    await session.refresh(template)
    return template


@router.get(
    "",
    operation_id="list_pipeline_templates",
    response_model=list[PipelineTemplateRead],
)
async def list_pipeline_templates(
    session: RequireMainDBSession,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[PipelineTemplate]:
    result = await session.scalars(
        select(PipelineTemplate)
        .order_by(PipelineTemplate.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    return list(result)


@router.get(
    "/{template_id}",
    operation_id="get_pipeline_template",
    response_model=PipelineTemplateRead,
)
async def get_pipeline_template(
    template_id: UUID,
    session: RequireMainDBSession,
) -> PipelineTemplate:
    template = await session.get(PipelineTemplate, template_id)
    if template is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return template


@router.patch(
    "/{template_id}",
    operation_id="update_pipeline_template",
    response_model=PipelineTemplateRead,
)
async def update_pipeline_template(
    template_id: UUID,
    payload: PipelineTemplateUpdate,
    session: RequireMainDBSession,
) -> PipelineTemplate:
    template = await session.get(PipelineTemplate, template_id)
    if template is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(template, field, value)

    await session.commit()
    await session.refresh(template)
    return template


@router.delete(
    "/{template_id}",
    operation_id="delete_pipeline_template",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_pipeline_template(
    template_id: UUID,
    session: RequireMainDBSession,
) -> Response:
    template = await session.get(PipelineTemplate, template_id)
    if template is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    has_pipelines = await session.scalar(
        select(Pipeline.id)
        .where(Pipeline.template_id == template_id)
        .limit(1)
    )
    if has_pipelines is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Pipeline template is used by existing pipelines",
        )

    await session.delete(template)
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Pipeline template is used by existing pipelines",
        ) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
