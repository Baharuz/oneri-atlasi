"""doğrulanmış dış bağlantılar (Türkiye)

Revision ID: 0008
Revises: 0007
"""
from alembic import op
import sqlalchemy as sa

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("contents", sa.Column("external_links", sa.JSON(), nullable=True))

def downgrade():
    op.drop_column("contents", "external_links")
