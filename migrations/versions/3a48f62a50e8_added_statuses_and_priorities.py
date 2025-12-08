"""Added statuses and priorities

Revision ID: 3a48f62a50e8
Revises: 6e93f221aa4a
Create Date: 2025-11-29 02:02:21.116342

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "3a48f62a50e8"
down_revision: Union[str, Sequence[str], None] = "6e93f221aa4a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    priorities_table = sa.sql.table(
        "priorities",
        sa.sql.column("id", postgresql.INTEGER),
        sa.sql.column("name", postgresql.VARCHAR(64)),
    )

    statuses_table = sa.sql.table(
        "statuses",
        sa.sql.column("id", postgresql.INTEGER),
        sa.sql.column("name", postgresql.VARCHAR(64)),
    )

    op.bulk_insert(
        priorities_table,
        [
            {"id": 3, "name": "HIGH"},
            {"id": 2, "name": "MEDIUM"},
            {"id": 1, "name": "LOW"},
        ],
    )

    op.bulk_insert(
        statuses_table,
        [
            {"id": 1, "name": "NEW"},
            {"id": 2, "name": "PENDING"},
            {"id": 3, "name": "IN_PROGRESS"},
            {"id": 4, "name": "COMPLETED"},
            {"id": 5, "name": "FAILED"},
            {"id": 6, "name": "CANCELLED"},
        ],
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(sa.text("delete from priorities where id in (1,2,3);"))
    op.execute(sa.text("delete from statuses where id in (1,2,3,4,5,6);"))
