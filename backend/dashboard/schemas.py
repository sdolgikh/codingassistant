from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.models.pipeline import PipelineStatus


class PipelineTemplateCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    graph: dict[str, Any]


class PipelineTemplateUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    graph: dict[str, Any] | None = None

    @field_validator("name", "graph")
    @classmethod
    def reject_null_required_fields(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("This field cannot be null")
        return value


class PipelineTemplateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    graph: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class PipelineCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    template_id: UUID
    request: str = Field(min_length=1)


class PipelineUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    template_id: UUID | None = None
    request: str | None = Field(default=None, min_length=1)
    status: PipelineStatus | None = None

    @field_validator("template_id", "request", "status")
    @classmethod
    def reject_null_fields(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("This field cannot be null")
        return value


class PipelineRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    template_id: UUID
    request: str
    status: PipelineStatus
    created_at: datetime
    updated_at: datetime
