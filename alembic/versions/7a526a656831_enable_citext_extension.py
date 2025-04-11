"""Enable citext extension

Revision ID: 7a526a656831
Revises: 7e8e26872ba0
Create Date: 2025-02-21 09:06:24.114523

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7a526a656831'
down_revision: Union[str, None] = '7e8e26872ba0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS citext;")


def downgrade() -> None:
    op.execute("DROP EXTENSION IF EXISTS citext;")
