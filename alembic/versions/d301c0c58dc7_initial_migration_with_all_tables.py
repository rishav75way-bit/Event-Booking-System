"""Initial migration with all tables

Revision ID: d301c0c58dc7
Revises: 
Create Date: 2026-01-19 16:45:26.122463

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


                                        
revision: str = 'd301c0c58dc7'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
                                                                 
    op.alter_column('booking', 'booking_status',
               existing_type=sa.VARCHAR(),
               type_=sa.Enum('CONFIRMED', 'CANCELLED', name='bookingstatus'),
               nullable=False,
               existing_server_default=sa.text("'CONFIRMED'::character varying"))
    op.alter_column('event', 'price',
               existing_type=sa.DOUBLE_PRECISION(precision=53),
               nullable=False,
               existing_server_default=sa.text('0.0'))
                                  


def downgrade() -> None:
    """Downgrade schema."""
                                                                 
    op.alter_column('event', 'price',
               existing_type=sa.DOUBLE_PRECISION(precision=53),
               nullable=True,
               existing_server_default=sa.text('0.0'))
    op.alter_column('booking', 'booking_status',
               existing_type=sa.Enum('CONFIRMED', 'CANCELLED', name='bookingstatus'),
               type_=sa.VARCHAR(),
               nullable=True,
               existing_server_default=sa.text("'CONFIRMED'::character varying"))
                                  
