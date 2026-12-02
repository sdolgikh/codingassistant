from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.dashboard.database import get_session
from backend.dashboard.schemas import PipelineCreate, PipelineRead, PipelineUpdate
from backend.models import Pipeline, PipelineTemplate


router = APIRouter(prefix="/pipelines", tags=["Pipelines"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.post("", response_model=PipelineRead, status_code=status.HTTP_201_CREATED)
async def create_pipeline(
    payload: PipelineCreate,
    session: SessionDependency,
) -> Pipeline:
    template = await session.get(PipelineTemplate, payload.template_id)
    if template is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pipeline template not found",
        )

    pipeline = Pipeline(**payload.model_dump())
    session.add(pipeline)
    await session.commit()
    await session.refresh(pipeline)
    return pipeline


@router.get("", response_model=list[PipelineRead])
async def list_pipelines(
    session: SessionDependency,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[Pipeline]:
    result = await session.scalars(
        select(Pipeline)
        .order_by(Pipeline.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    return list(result)


@router.get("/{pipeline_id}", response_model=PipelineRead)
async def get_pipeline(
    pipeline_id: UUID,
    session: SessionDependency,
) -> Pipeline:
    pipeline = await session.get(Pipeline, pipeline_id)
    if pipeline is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return pipeline


@router.patch("/{pipeline_id}", response_model=PipelineRead)
async def update_pipeline(
    pipeline_id: UUID,
    payload: PipelineUpdate,
    session: SessionDependency,
) -> Pipeline:
    pipeline = await session.get(Pipeline, pipeline_id)
    if pipeline is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    updates = payload.model_dump(exclude_unset=True)
    template_id = updates.get("template_id")
    if template_id is not None:
        template = await session.get(PipelineTemplate, template_id)
        if template is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pipeline template not found",
            )

    for field, value in updates.items():
        setattr(pipeline, field, value)

    await session.commit()
    await session.refresh(pipeline)
    return pipeline


@router.delete(
    "/{pipeline_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_pipeline(
    pipeline_id: UUID,
    session: SessionDependency,
) -> Response:
    pipeline = await session.get(Pipeline, pipeline_id)
    if pipeline is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    await session.delete(pipeline)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
