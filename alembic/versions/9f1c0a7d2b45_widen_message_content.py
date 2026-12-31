"""widen message content to text

Revision ID: 9f1c0a7d2b45
Revises: cd2aaa85619d
Create Date: 2026-12-31 18:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9f1c0a7d2b45'
down_revision: Union[str, Sequence[str], None] = 'cd2aaa85619d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        'messages',
        'content',
        existing_type=sa.String(length=5000),
        type_=sa.Text(),
        existing_nullable=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        'messages',
        'content',
        existing_type=sa.Text(),
        type_=sa.String(length=5000),
        existing_nullable=False,
    )
