"""Tabela de histórico e auditoria de contratos

Revision ID: 0003_contract_history_audit
Revises: 0002_billing_and_consumption_index
Create Date: 2026-06-13 00:20:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = "0003_contract_history_audit"
down_revision = "0002_billing_and_consumption_index"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "contratos_historico",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("contrato_id", sa.Integer(), sa.ForeignKey("contratos.id", ondelete="CASCADE"), nullable=False),
        sa.Column("status_anterior", sa.String(length=20), nullable=False),
        sa.Column("status_novo", sa.String(length=20), nullable=False),
        sa.Column("observacao", sa.String(length=255), nullable=True),
        sa.Column("alterado_em", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("alterado_por", sa.String(length=120), nullable=True),
        sa.CheckConstraint("status_anterior IN ('ATIVO', 'SUSPENSO', 'CANCELADO')", name="ck_contrato_hist_status_anterior"),
        sa.CheckConstraint("status_novo IN ('ATIVO', 'SUSPENSO', 'CANCELADO')", name="ck_contrato_hist_status_novo"),
    )
    op.create_index("ix_contratos_historico_contrato_id", "contratos_historico", ["contrato_id"])


def downgrade() -> None:
    op.drop_index("ix_contratos_historico_contrato_id", table_name="contratos_historico")
    op.drop_table("contratos_historico")
