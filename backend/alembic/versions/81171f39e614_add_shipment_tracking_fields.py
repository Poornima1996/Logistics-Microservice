"""add_shipment_tracking_fields

Revision ID: 81171f39e614
Revises: 001
Create Date: 2026-01-15 10:23:16.737483

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '81171f39e614'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add shipment tracking columns to orders table
    op.add_column('orders', sa.Column('updated_at', sa.DateTime(), nullable=True))
    op.add_column('orders', sa.Column('shipped_at', sa.DateTime(), nullable=True))
    op.add_column('orders', sa.Column('delivered_at', sa.DateTime(), nullable=True))


def downgrade() -> None:
    # Remove shipment tracking columns
    op.drop_column('orders', 'delivered_at')
    op.drop_column('orders', 'shipped_at')
    op.drop_column('orders', 'updated_at')

