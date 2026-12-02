"""assessment revision attachments"""
from alembic import op
import sqlalchemy as sa

revision = "a4b8c2d913e7"
down_revision = "f33d4a1c8b92"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "assessment_revision",
        sa.Column("attachment_file_id", sa.UUID(), nullable=True),
    )
    op.create_foreign_key(
        "assessment_revision_attachment_file_id_fkey",
        "assessment_revision",
        "stored_file",
        ["attachment_file_id"],
        ["id"],
    )


def downgrade():
    op.drop_constraint(
        "assessment_revision_attachment_file_id_fkey",
        "assessment_revision",
        type_="foreignkey",
    )
    op.drop_column("assessment_revision", "attachment_file_id")
