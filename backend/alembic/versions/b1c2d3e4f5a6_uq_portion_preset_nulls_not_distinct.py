"""Enforce NULLS NOT DISTINCT on uq_portion_preset_item_size.

Revision ID: b1c2d3e4f5a6
Revises: 0857d9e835e5
Create Date: 2027-01-01 15:05:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "b1c2d3e4f5a6"
down_revision: Union[str, None] = "0857d9e835e5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(
        "uq_portion_preset_item_size",
        "portion_presets",
        type_="unique",
    )
    op.execute(
        "ALTER TABLE portion_presets "
        "ADD CONSTRAINT uq_portion_preset_item_size "
        "UNIQUE NULLS NOT DISTINCT (food_id, recipe_id, size_label)"
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_portion_preset_item_size",
        "portion_presets",
        type_="unique",
    )
    op.create_unique_constraint(
        "uq_portion_preset_item_size",
        "portion_presets",
        ["food_id", "recipe_id", "size_label"],
    )
