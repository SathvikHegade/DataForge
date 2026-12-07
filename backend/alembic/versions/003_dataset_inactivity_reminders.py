"""track dataset activity and inactivity reminder status

Revision ID: 003_dataset_inactivity_reminders
Revises: 002_add_dataset_source
Create Date: 2026-12-07 14:30:00

"""
from alembic import op
import sqlalchemy as sa

revision = "003_dataset_inactivity_reminders"
down_revision = "002_add_dataset_source"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("datasets", sa.Column("last_accessed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("datasets", sa.Column("retention_reminded_at", sa.DateTime(timezone=True), nullable=True))
    op.execute("UPDATE datasets SET last_accessed_at = updated_at WHERE last_accessed_at IS NULL")
    op.create_index("ix_datasets_last_accessed_at", "datasets", ["last_accessed_at"])


def downgrade() -> None:
    op.drop_index("ix_datasets_last_accessed_at", table_name="datasets")
    op.drop_column("datasets", "retention_reminded_at")
    op.drop_column("datasets", "last_accessed_at")
