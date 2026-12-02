"""initial migration

Revision ID: e814e73c17d5
Revises: 
Create Date: 2026-12-02 09:57:13.069517

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'e814e73c17d5'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('pipeline_templates',
                    sa.Column('id', sa.Uuid(), nullable=False),
                    sa.Column('name', sa.String(length=255), nullable=False),
                    sa.Column('description', sa.Text(), nullable=True),
                    sa.Column('graph', postgresql.JSONB(
                        astext_type=sa.Text()), nullable=False),
                    sa.Column('created_at', sa.DateTime(timezone=True),
                              server_default=sa.text('now()'), nullable=False),
                    sa.Column('updated_at', sa.DateTime(timezone=True),
                              server_default=sa.text('now()'), nullable=False),
                    sa.PrimaryKeyConstraint('id')
                    )
    op.create_table('pipelines',
                    sa.Column('id', sa.Uuid(), nullable=False),
                    sa.Column('template_id', sa.Uuid(), nullable=False),
                    sa.Column('request', sa.Text(), nullable=False),
                    sa.Column('status', sa.Enum('pending', 'running', 'completed', 'failed', 'cancelled',
                                                name='pipelinestatus', native_enum=False, length=32), nullable=False),
                    sa.Column('created_at', sa.DateTime(timezone=True),
                              server_default=sa.text('now()'), nullable=False),
                    sa.Column('updated_at', sa.DateTime(timezone=True),
                              server_default=sa.text('now()'), nullable=False),
                    sa.ForeignKeyConstraint(
                        ['template_id'], ['pipeline_templates.id'], ondelete='RESTRICT'),
                    sa.PrimaryKeyConstraint('id')
                    )


def downgrade() -> None:
    op.drop_table('pipelines')
    op.drop_table('pipeline_templates')
