"""add_chat_histories_table

Revision ID: c9a8b7e6f5d4
Revises: merge_fiber_and_foods
Create Date: 2026-04-23 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "c9a8b7e6f5d4"
down_revision: Union[str, None] = "merge_fiber_and_foods"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "chat_histories",
        sa.Column("chat_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.user_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("session_id", sa.String(length=100), nullable=True),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("response", sa.Text(), nullable=False),
        sa.Column(
            "keywords",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "ai_sources",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column("processing_time_ms", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
            comment="Record creation timestamp",
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
            comment="Record last update timestamp",
        ),
        sa.Column(
            "is_deleted",
            sa.Boolean(),
            server_default="false",
            nullable=False,
            comment="Trạng thái xóa (False=Active, True=Deleted)",
        ),
        sa.Column(
            "deleted_at",
            sa.DateTime(timezone=True),
            nullable=True,
            comment="Soft delete timestamp",
        ),
        sa.CheckConstraint(
            "processing_time_ms IS NULL OR processing_time_ms >= 0",
            name="valid_chat_processing_time",
        ),
    )

    op.create_index("ix_chat_histories_user_id", "chat_histories", ["user_id"], unique=False)
    op.create_index("ix_chat_histories_session_id", "chat_histories", ["session_id"], unique=False)
    op.create_index("ix_chat_histories_is_deleted", "chat_histories", ["is_deleted"], unique=False)
    op.create_index(
        "idx_chat_histories_user_created_at",
        "chat_histories",
        ["user_id", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("idx_chat_histories_user_created_at", table_name="chat_histories")
    op.drop_index("ix_chat_histories_is_deleted", table_name="chat_histories")
    op.drop_index("ix_chat_histories_session_id", table_name="chat_histories")
    op.drop_index("ix_chat_histories_user_id", table_name="chat_histories")
    op.drop_table("chat_histories")
