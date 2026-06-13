"""Adição de índice de cobrança e consumo

Revision ID: 0002_billing_and_consumption_index
Revises: 0001_initial_schema
Create Date: 2026-06-13 00:10:00.000000

"""
from alembic import op


revision = "0002_billing_and_consumption_index"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index(
        "ix_faturas_status_vencimento",
        "faturas",
        ["status", "vencimento"],
    )


def downgrade() -> None:
    op.drop_index("ix_faturas_status_vencimento", table_name="faturas")
