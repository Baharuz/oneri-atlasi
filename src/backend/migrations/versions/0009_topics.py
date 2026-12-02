"""Editorial plot subject classification."""
from alembic import op
import sqlalchemy as sa

revision = '0009'
down_revision = '0008'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('contents', sa.Column('topics', sa.JSON(), nullable=False, server_default='[]'))


def downgrade():
    op.drop_column('contents', 'topics')
