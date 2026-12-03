from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    DateTime,
    FetchedValue,
    ForeignKey,
    Text,
    Uuid,
    func,
)
from sqlalchemy import (
    Enum as SQLAlchemyEnum,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.base import Base

if TYPE_CHECKING:
    from backend.models.pipeline_template import PipelineTemplate


class PipelineStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Pipeline(Base):
    __tablename__ = "pipelines"

    __mapper_args__ = {"eager_defaults": True}

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid4)
    template_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("pipeline_templates.id", ondelete="RESTRICT"),
        nullable=False,
    )
    request: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[PipelineStatus] = mapped_column(
        SQLAlchemyEnum(
            PipelineStatus,
            native_enum=False,
            values_callable=lambda statuses: [
                status.value for status in statuses],
            length=32,
        ),
        default=PipelineStatus.PENDING,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        server_onupdate=FetchedValue(),
        nullable=False,
    )

    template: Mapped[PipelineTemplate] = relationship(
        back_populates="pipelines")
