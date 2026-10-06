"""add_recipe_support_and_active_plan_index_to_meal_plans

Revision ID: 0857d9e835e5
Revises: 847772f1671c
Create Date: 2026-10-06 06:08:19.399617

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0857d9e835e5'
down_revision: Union[str, None] = '847772f1671c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add recipe_id column to meal_plan_items
    op.add_column(
        'meal_plan_items',
        sa.Column(
            'recipe_id',
            sa.UUID(),
            nullable=True,
            comment='Reference to recipe (optional, mutually exclusive with food_id)'
        )
    )

    # 2. Add foreign key to recipes.recipe_id with ON DELETE CASCADE
    op.create_foreign_key(
        'fk_meal_plan_items_recipe_id_recipes',
        'meal_plan_items',
        'recipes',
        ['recipe_id'],
        ['recipe_id'],
        ondelete='CASCADE'
    )

    # 3. Add index on meal_plan_items(recipe_id)
    op.create_index(
        op.f('ix_meal_plan_items_recipe_id'),
        'meal_plan_items',
        ['recipe_id'],
        unique=False
    )

    # 4. Add XOR check constraint: exactly one of food_id or recipe_id must be provided
    op.create_check_constraint(
        'check_meal_plan_item_food_or_recipe_not_both',
        'meal_plan_items',
        '(food_id IS NOT NULL AND recipe_id IS NULL) OR (food_id IS NULL AND recipe_id IS NOT NULL)'
    )

    # 5. Add partial unique index on meal_plans(user_id) for active, non-deleted plans
    op.create_index(
        'one_active_meal_plan_per_user_idx',
        'meal_plans',
        ['user_id'],
        unique=True,
        postgresql_where=sa.text('is_active IS TRUE AND is_deleted IS FALSE')
    )


def downgrade() -> None:
    # 1. Drop active plan partial unique index
    op.drop_index(
        'one_active_meal_plan_per_user_idx',
        table_name='meal_plans'
    )

    # 2. Drop XOR check constraint
    op.drop_constraint(
        'check_meal_plan_item_food_or_recipe_not_both',
        'meal_plan_items',
        type_='check'
    )

    # 3. Drop index on recipe_id
    op.drop_index(
        op.f('ix_meal_plan_items_recipe_id'),
        table_name='meal_plan_items'
    )

    # 4. Drop foreign key constraint
    op.drop_constraint(
        'fk_meal_plan_items_recipe_id_recipes',
        'meal_plan_items',
        type_='foreignkey'
    )

    # 5. Drop recipe_id column
    op.drop_column('meal_plan_items', 'recipe_id')
