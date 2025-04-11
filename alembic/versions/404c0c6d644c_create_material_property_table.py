"""Create Material Property table

Revision ID: 404c0c6d644c
Revises: bd3c76a9e919
Create Date: 2025-02-21 09:21:15.058889

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects.postgresql import ENUM

# revision identifiers, used by Alembic.
revision: str = '404c0c6d644c'
down_revision: Union[str, None] = 'bd3c76a9e919'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.create_table('material_properties',
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('code', postgresql.CITEXT(), nullable=False),
    sa.Column('description', postgresql.CITEXT(), nullable=False),
    sa.Column('format', sa.Enum('Code', 'Text', 'Number', 'Boolean', 'FreeText', name='material_property_format'), nullable=False),
    sa.Column('created_by', sa.Integer(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=True),
    sa.Column('updated_by', sa.Integer(), nullable=True),
    sa.Column('updated_at', sa.DateTime(), nullable=True),
    sa.ForeignKeyConstraint(['created_by'], ['users.id'], ),
    sa.ForeignKeyConstraint(['updated_by'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('code'),
    sa.UniqueConstraint('description')
    )
    op.create_index('idx_material_properties_code', 'material_properties', ['code'], unique=False)
    op.create_index('idx_material_properties_description', 'material_properties', ['description'], unique=False)
    op.create_index('idx_material_properties_format', 'material_properties', ['format'], unique=False)


def downgrade() -> None:
    op.drop_index('idx_material_properties_format', table_name='material_properties')
    op.drop_index('idx_material_properties_description', table_name='material_properties')
    op.drop_index('idx_material_properties_code', table_name='material_properties')
    op.drop_table('material_properties')
