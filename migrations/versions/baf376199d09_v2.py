"""v2

Revision ID: baf376199d09
Revises: 4d1a1bde1746
Create Date: 2026-12-11 02:15:38.729820

"""

from typing import Sequence
from typing import Union

from alembic import op
import sqlalchemy as sa


failure_type_enum = sa.Enum(
    "DATA",
    "TECHNICAL",
    name="failure_type",
)


revision: str = "baf376199d09"
down_revision: Union[str, None] = "4d1a1bde1746"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    bind = op.get_bind()

    failure_type_enum.create(
        bind,
        checkfirst=True,
    )

    op.add_column(
        "fiscal_documents",
        sa.Column(
            "failure_type",
            failure_type_enum,
            nullable=True,
        ),
    )

    op.add_column(
        "offline_receipts",
        sa.Column(
            "fiscal_document_id",
            sa.Integer(),
            nullable=False,
        ),
    )

    op.create_index(
        op.f(
            "ix_offline_receipts_fiscal_document_id"
        ),
        "offline_receipts",
        ["fiscal_document_id"],
        unique=True,
    )

    op.create_foreign_key(
        "fk_offline_receipt_document",
        "offline_receipts",
        "fiscal_documents",
        ["fiscal_document_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.drop_constraint(
        op.f("uq_webhook_event"),
        "webhook_events",
        type_="unique",
    )


def downgrade() -> None:

    op.create_unique_constraint(
        op.f("uq_webhook_event"),
        "webhook_events",
        [
            "action",
            "object_name",
            "object_id",
        ],
    )

    op.drop_constraint(
        "fk_offline_receipt_document",
        "offline_receipts",
        type_="foreignkey",
    )

    op.drop_index(
        op.f(
            "ix_offline_receipts_fiscal_document_id"
        ),
        table_name="offline_receipts",
    )

    op.drop_column(
        "offline_receipts",
        "fiscal_document_id",
    )

    op.drop_column(
        "fiscal_documents",
        "failure_type",
    )

    failure_type_enum.drop(
        op.get_bind(),
        checkfirst=True,
    )