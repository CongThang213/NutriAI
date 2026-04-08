"""drop unused columns from foods

Revision ID: 048db8ddfec9
Revises: a3c8d9e2f4b1
Create Date: 2026-03-23 10:28:54.393063

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '048db8ddfec9'
down_revision: Union[str, None] = 'a3c8d9e2f4b1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _get_food_column_names() -> set[str]:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    return {column["name"] for column in inspector.get_columns("foods")}


def upgrade():
    existing_columns = _get_food_column_names()
    target_columns = ["fiber_per_100g", "sugar_per_100g", "sodium_per_100g", "barcode"]
    columns_to_drop = [column for column in target_columns if column in existing_columns]

    if not columns_to_drop:
        return

    with op.batch_alter_table('foods') as batch_op:
        for column in columns_to_drop:
            batch_op.drop_column(column)

def downgrade():
    existing_columns = _get_food_column_names()
    columns_to_add = []

    if 'fiber_per_100g' not in existing_columns:
        columns_to_add.append(sa.Column('fiber_per_100g', sa.DECIMAL(6, 2), server_default='0', nullable=True))
    if 'sugar_per_100g' not in existing_columns:
        columns_to_add.append(sa.Column('sugar_per_100g', sa.DECIMAL(6, 2), server_default='0', nullable=True))
    if 'sodium_per_100g' not in existing_columns:
        columns_to_add.append(sa.Column('sodium_per_100g', sa.DECIMAL(8, 2), server_default='0', nullable=True))
    if 'barcode' not in existing_columns:
        columns_to_add.append(sa.Column('barcode', sa.String(50), unique=True, nullable=True))

    if not columns_to_add:
        return

    with op.batch_alter_table('foods') as batch_op:
        for column in columns_to_add:
            batch_op.add_column(column)
