"""
Alembic migration to drop fiber_per_serving from recipes table.
"""

# revision identifiers, used by Alembic.
revision = 'd1e2f3g4h5'
down_revision = 'de78b295d9d0'
branch_labels = None
depends_on = None
from alembic import op
import sqlalchemy as sa

def upgrade():
    with op.batch_alter_table('recipes') as batch_op:
        batch_op.drop_column('fiber_per_serving')

def downgrade():
    with op.batch_alter_table('recipes') as batch_op:
        batch_op.add_column(sa.Column('fiber_per_serving', sa.DECIMAL(6, 2), nullable=True, comment="Fiber per serving (g)"))
