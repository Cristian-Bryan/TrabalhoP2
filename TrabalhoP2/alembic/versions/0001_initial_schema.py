"""Estrutura inicial das tabelas principais

Revision ID: 0001_initial_schema
Revises: 
Create Date: 2026-06-13 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "clientes",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("nome", sa.String(length=150), nullable=False),
        sa.Column("cpf", sa.String(length=11), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("telefone", sa.String(length=20), nullable=True),
        sa.Column("data_nascimento", sa.Date(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False, server_default=sa.text("'ATIVO'")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint("length(cpf) = 11", name="ck_cliente_cpf_tamanho"),
        sa.CheckConstraint("status IN ('ATIVO', 'INATIVO', 'BLOQUEADO')", name="ck_cliente_status"),
        sa.UniqueConstraint("cpf", name="uq_cliente_cpf"),
        sa.UniqueConstraint("email", name="uq_cliente_email"),
    )
    op.create_table(
        "planos",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("nome", sa.String(length=120), nullable=False),
        sa.Column("descricao", sa.String(length=500), nullable=True),
        sa.Column("mensalidade", sa.Numeric(10, 2), nullable=False),
        sa.Column("franquia_gb", sa.Integer(), nullable=False),
        sa.Column("velocidade_mbps", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False, server_default=sa.text("'ATIVO'")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint("mensalidade > 0", name="ck_plano_mensalidade_positiva"),
        sa.CheckConstraint("franquia_gb > 0", name="ck_plano_franquia_positiva"),
        sa.CheckConstraint("status IN ('ATIVO', 'INATIVO')", name="ck_plano_status"),
        sa.UniqueConstraint("nome", name="uq_plano_nome"),
    )
    op.create_table(
        "contratos",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("numero_contrato", sa.String(length=30), nullable=False),
        sa.Column("cliente_id", sa.Integer(), sa.ForeignKey("clientes.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("plano_id", sa.Integer(), sa.ForeignKey("planos.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("data_inicio", sa.Date(), nullable=False),
        sa.Column("data_fim", sa.Date(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False, server_default=sa.text("'ATIVO'")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint("data_fim IS NULL OR data_fim >= data_inicio", name="ck_contrato_datas_validas"),
        sa.CheckConstraint("status IN ('ATIVO', 'SUSPENSO', 'CANCELADO')", name="ck_contrato_status"),
        sa.UniqueConstraint("numero_contrato", name="uq_contrato_numero"),
    )
    op.create_table(
        "faturas",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("contrato_id", sa.Integer(), sa.ForeignKey("contratos.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("numero_fatura", sa.String(length=30), nullable=False),
        sa.Column("competencia", sa.Date(), nullable=False),
        sa.Column("data_emissao", sa.Date(), nullable=False),
        sa.Column("vencimento", sa.Date(), nullable=False),
        sa.Column("valor_total", sa.Numeric(10, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("status", sa.String(length=20), nullable=False, server_default=sa.text("'ABERTA'")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint("valor_total >= 0", name="ck_fatura_valor_nao_negativo"),
        sa.CheckConstraint("status IN ('ABERTA', 'PAGA', 'VENCIDA', 'CANCELADA')", name="ck_fatura_status"),
        sa.UniqueConstraint("numero_fatura", name="uq_fatura_numero"),
        sa.UniqueConstraint("contrato_id", "competencia", name="uq_fatura_contrato_competencia"),
    )
    op.create_table(
        "consumos",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("contrato_id", sa.Integer(), sa.ForeignKey("contratos.id", ondelete="CASCADE"), nullable=False),
        sa.Column("fatura_id", sa.Integer(), sa.ForeignKey("faturas.id", ondelete="SET NULL"), nullable=True),
        sa.Column("data_consumo", sa.DateTime(timezone=True), nullable=False),
        sa.Column("tipo", sa.String(length=50), nullable=False),
        sa.Column("quantidade", sa.Numeric(12, 3), nullable=False),
        sa.Column("unidade", sa.String(length=20), nullable=False),
        sa.Column("valor_unitario", sa.Numeric(10, 4), nullable=False),
        sa.Column("valor_total", sa.Numeric(10, 2), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint("quantidade > 0", name="ck_consumo_quantidade_positiva"),
        sa.CheckConstraint("valor_unitario >= 0", name="ck_consumo_valor_unitario_nao_negativo"),
        sa.CheckConstraint("valor_total >= 0", name="ck_consumo_valor_total_nao_negativo"),
        sa.UniqueConstraint("contrato_id", "data_consumo", "tipo", name="uq_consumo_evento"),
    )
    op.create_index("ix_contratos_cliente_id", "contratos", ["cliente_id"])
    op.create_index("ix_contratos_plano_id", "contratos", ["plano_id"])
    op.create_index("ix_faturas_contrato_id", "faturas", ["contrato_id"])
    op.create_index("ix_consumos_contrato_id", "consumos", ["contrato_id"])
    op.create_index(
        "uq_contrato_cliente_ativo",
        "contratos",
        ["cliente_id"],
        unique=True,
        postgresql_where=sa.text("status = 'ATIVO'"),
    )


def downgrade() -> None:
    op.drop_index("uq_contrato_cliente_ativo", table_name="contratos")
    op.drop_index("ix_consumos_contrato_id", table_name="consumos")
    op.drop_index("ix_faturas_contrato_id", table_name="faturas")
    op.drop_index("ix_contratos_plano_id", table_name="contratos")
    op.drop_index("ix_contratos_cliente_id", table_name="contratos")
    op.drop_table("consumos")
    op.drop_table("faturas")
    op.drop_table("contratos")
    op.drop_table("planos")
    op.drop_table("clientes")
