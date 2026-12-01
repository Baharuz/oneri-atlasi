"""doğrulanmış katalog ayrıntıları ve IMDb puanı

Revision ID: 0006
Revises: 0005
"""
from alembic import op
import sqlalchemy as sa

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("contents", sa.Column("imdb_rating", sa.Float(), nullable=True))
    op.add_column("contents", sa.Column("imdb_rating_source", sa.String(500), nullable=True))
    op.add_column("contents", sa.Column("imdb_rating_captured_on", sa.Date(), nullable=True))
    op.add_column("contents", sa.Column("first_air_date", sa.Date(), nullable=True))
    op.add_column("contents", sa.Column("last_air_date", sa.Date(), nullable=True))
    op.add_column("contents", sa.Column("season_count", sa.Integer(), nullable=True))
    op.add_column("contents", sa.Column("episode_count", sa.Integer(), nullable=True))
    op.add_column("contents", sa.Column("runtime_status", sa.String(40), nullable=True))
    op.add_column("contents", sa.Column("main_cast", sa.JSON(), nullable=True))
    op.add_column("contents", sa.Column("episodes", sa.JSON(), nullable=True))
    op.add_column("contents", sa.Column("episodes_source_url", sa.String(500), nullable=True))

def downgrade():
    op.drop_column("contents", "episodes_source_url")
    op.drop_column("contents", "episodes")
    op.drop_column("contents", "main_cast")
    op.drop_column("contents", "runtime_status")
    op.drop_column("contents", "episode_count")
    op.drop_column("contents", "season_count")
    op.drop_column("contents", "last_air_date")
    op.drop_column("contents", "first_air_date")
    op.drop_column("contents", "imdb_rating_captured_on")
    op.drop_column("contents", "imdb_rating_source")
    op.drop_column("contents", "imdb_rating")
