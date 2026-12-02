from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.dashboard.database import get_session
from backend.dashboard.schemas import (
    PipelineTemplateCreate,
    PipelineTemplateRead,
    PipelineTemplateUpdate,
)
from backend.models import Pipeline, PipelineTemplate


router = APIRouter(prefix="/pipeline-templates", tags=["Pipeline templates"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.post(
    "",
    response_model=PipelineTemplateRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_pipeline_template(
    payload: PipelineTemplateCreate,
    session: SessionDependency,
) -> PipelineTemplate:
    template = PipelineTemplate(**payload.model_dump())
    session.add(template)
    await session.commit()
    await session.refresh(template)
    return template


@router.get("", response_model=list[PipelineTemplateRead])
async def list_pipeline_templates(
    session: SessionDependency,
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


@router.get("/{template_id}", response_model=PipelineTemplateRead)
async def get_pipeline_template(
    template_id: UUID,
    session: SessionDependency,
) -> PipelineTemplate:
    template = await session.get(PipelineTemplate, template_id)
    if template is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return template


@router.patch("/{template_id}", response_model=PipelineTemplateRead)
async def update_pipeline_template(
    template_id: UUID,
    payload: PipelineTemplateUpdate,
    session: SessionDependency,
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
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_pipeline_template(
    template_id: UUID,
    session: SessionDependency,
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
