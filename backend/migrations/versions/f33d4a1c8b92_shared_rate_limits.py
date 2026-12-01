"""shared database-backed rate limits"""
from alembic import op
import sqlalchemy as sa

revision = "f33d4a1c8b92"
down_revision = "8a6e4c1d9f23"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "rate_limit_entry",
        sa.Column("key", sa.String(length=200), nullable=False),
        sa.Column("window_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("count", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("key"),
    )


def downgrade():
    op.drop_table("rate_limit_entry")
