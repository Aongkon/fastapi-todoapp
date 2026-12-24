"""phone number column adding for our users table

Revision ID: 112ed51600ca
Revises: 
Create Date: 2026-12-22 11:56:46.244418

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '112ed51600ca'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('users', sa.Column('phone_number', sa.String(), nullable = True)) # postgre use kortesi tai string er size dei ni --- mysql use korle sa.String(20) evhabe size mention kore dewa lagto


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('users', 'phone_number')
