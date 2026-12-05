"""Version prospectus subjects per school year."""
from alembic import op
import sqlalchemy as sa

revision = "5b7f0a2e9c41"
down_revision = "a4b8c2d913e7"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "school_year",
        sa.Column("prospectus_initialized", sa.Boolean(), server_default=sa.false(),
                  nullable=False),
    )
    op.add_column("subject", sa.Column("school_year_id", sa.UUID(), nullable=True))
    op.create_foreign_key(
        "subject_school_year_id_fkey", "subject", "school_year", ["school_year_id"], ["id"])
    op.create_index("ix_subject_school_year_id", "subject", ["school_year_id"])

    op.drop_constraint("subject_college_code_unique", "subject", type_="unique")
    op.drop_index("subject_unassigned_code_unique", table_name="subject")
    op.create_index(
        "subject_year_college_code_unique", "subject",
        ["school_year_id", "college_id", "code"], unique=True,
        postgresql_where=sa.text(
            "school_year_id IS NOT NULL AND college_id IS NOT NULL"),
    )
    op.create_index(
        "subject_year_unassigned_code_unique", "subject", ["school_year_id", "code"],
        unique=True,
        postgresql_where=sa.text(
            "school_year_id IS NOT NULL AND college_id IS NULL"),
    )
    op.create_index(
        "subject_master_college_code_unique", "subject", ["college_id", "code"],
        unique=True,
        postgresql_where=sa.text(
            "school_year_id IS NULL AND college_id IS NOT NULL"),
    )
    op.create_index(
        "subject_master_unassigned_code_unique", "subject", ["code"], unique=True,
        postgresql_where=sa.text(
            "school_year_id IS NULL AND college_id IS NULL"),
    )


def downgrade():
    connection = op.get_bind()
    has_versions = connection.scalar(sa.text("""
        SELECT EXISTS (
            SELECT 1 FROM subject WHERE school_year_id IS NOT NULL
        )
    """))
    if has_versions:
        raise RuntimeError(
            "Cannot downgrade while school-year prospectus versions exist; "
            "downgrading would discard year-specific curriculum data.")

    op.drop_index("subject_master_unassigned_code_unique", table_name="subject")
    op.drop_index("subject_master_college_code_unique", table_name="subject")
    op.drop_index("subject_year_unassigned_code_unique", table_name="subject")
    op.drop_index("subject_year_college_code_unique", table_name="subject")
    op.create_unique_constraint(
        "subject_college_code_unique", "subject", ["college_id", "code"])
    op.create_index(
        "subject_unassigned_code_unique", "subject", ["code"], unique=True,
        postgresql_where=sa.text("college_id IS NULL"))
    op.drop_index("ix_subject_school_year_id", table_name="subject")
    op.drop_constraint("subject_school_year_id_fkey", "subject", type_="foreignkey")
    op.drop_column("subject", "school_year_id")
    op.drop_column("school_year", "prospectus_initialized")
