"""initial migration

Revision ID: 32ccb07d5922
Revises: 
Create Date: 2026-12-04 18:55:45.935409

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '32ccb07d5922'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.create_table(
        'revoked_tokens',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('jti', sa.String(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        op.f('ix_revoked_tokens_jti'),
        'revoked_tokens',
        ['jti'],
        unique=True
    )

    op.create_index(
        op.f('ix_revoked_tokens_id'),
        'revoked_tokens',
        ['id'],
        unique=False
    )
    # ### end Alembic commands ###


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_index(
        op.f('ix_revoked_tokens_id'),
        table_name='revoked_tokens'
    )

    op.drop_index(
        op.f('ix_revoked_tokens_jti'),
        table_name='revoked_tokens'
    )

    op.drop_table('revoked_tokens')
    # ### end Alembic commands ###
