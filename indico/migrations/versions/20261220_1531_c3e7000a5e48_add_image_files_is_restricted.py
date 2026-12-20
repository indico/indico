"""Add image_files.is_restricted

Revision ID: c3e7000a5e48
Revises: 73b2a6245c40
Create Date: 2026-12-20 15:31:21.934167
"""

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = 'c3e7000a5e48'
down_revision = '73b2a6245c40'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('image_files', sa.Column('is_restricted', sa.Boolean(), nullable=False, server_default='false'),
                  schema='events')
    op.alter_column('image_files', 'is_restricted', server_default=None, schema='events')


def downgrade():
    op.drop_column('image_files', 'is_restricted', schema='events')
