"""
add draft to truckerkcystatus enum

Revision ID: 8c1a0cdb7d90
Revises: 6b8d4f2e1a3b
Create Date: 2025-08-18 00:10:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = '8c1a0cdb7d90'
down_revision = '6b8d4f2e1a3b'
branch_labels = None
depends_on = None


def upgrade() -> None:
	# For MySQL, emulate enum alteration by creating a new enum and altering column
	# Since SQLAlchemy/Alembic with MySQL ENUM is tricky, use ALTER TABLE directly
	op.execute("ALTER TABLE trucker_kyc MODIFY COLUMN status ENUM('draft','submitted','auto_pass','auto_flag','needs_manual_review','approved','rejected') DEFAULT 'draft'")


def downgrade() -> None:
	op.execute("ALTER TABLE trucker_kyc MODIFY COLUMN status ENUM('submitted','auto_pass','auto_flag','needs_manual_review','approved','rejected') DEFAULT 'submitted'") 