
"""category update

Revision ID: 2d3954c225c7
Revises: 050427c0ce80
Create Date: 2026-12-04 17:16:54.303198
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '2d3954c225c7'
down_revision: Union[str, Sequence[str], None] = '050427c0ce80'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
