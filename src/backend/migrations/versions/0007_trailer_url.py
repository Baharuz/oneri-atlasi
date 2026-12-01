"""doğrulanmış fragman bağlantısı

Revision ID: 0007
Revises: 0006
"""
from alembic import op
import sqlalchemy as sa

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("contents", sa.Column("trailer_url", sa.String(500), nullable=True))

def downgrade():
    op.drop_column("contents", "trailer_url")
