"""add_recipe_tables

Revision ID: de78b295d9d0
Revises: de1d1b920b60
Create Date: 2026-01-07 17:08:56.507203

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'de78b295d9d0'
down_revision: Union[str, None] = 'de1d1b920b60'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
