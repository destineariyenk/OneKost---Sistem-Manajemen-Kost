"""add unique rental billing period

Revision ID: ebd23e2f3625
Revises: f8eacb3de4e6
Create Date: 2026-12-27 09:18:43.990901

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ebd23e2f3625'
down_revision: Union[str, Sequence[str], None] = 'f8eacb3de4e6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_unique_constraint(
        "uq_tagihan_sewa_periode",
        "tagihan",
        ["sewa_id", "periode"]
    )


def downgrade():
    op.drop_constraint(
        "uq_tagihan_sewa_periode",
        "tagihan",
        type_="unique"
    )