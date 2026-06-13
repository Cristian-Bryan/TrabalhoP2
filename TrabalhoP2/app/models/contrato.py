from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, Index, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.cliente import Cliente
    from app.models.consumo import Consumo
    from app.models.fatura import Fatura
    from app.models.plano import Plano


class Contrato(TimestampMixin, Base):
    __tablename__ = "contratos"
    __table_args__ = (
        UniqueConstraint("numero_contrato", name="uq_contrato_numero"),
        CheckConstraint(
            "data_fim IS NULL OR data_fim >= data_inicio",
            name="ck_contrato_datas_validas",
        ),
        CheckConstraint(
            "status IN ('ATIVO', 'SUSPENSO', 'CANCELADO')",
            name="ck_contrato_status",
        ),
        Index(
            "uq_contrato_cliente_ativo",
            "cliente_id",
            unique=True,
            postgresql_where=text("status = 'ATIVO'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    numero_contrato: Mapped[str] = mapped_column(String(30), nullable=False)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id", ondelete="RESTRICT"), nullable=False)
    plano_id: Mapped[int] = mapped_column(ForeignKey("planos.id", ondelete="RESTRICT"), nullable=False)
    data_inicio: Mapped[date] = mapped_column(Date, nullable=False, default=date.today)
    data_fim: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ATIVO")

    cliente: Mapped["Cliente"] = relationship(back_populates="contratos")
    plano: Mapped["Plano"] = relationship(back_populates="contratos")
    faturas: Mapped[list["Fatura"]] = relationship(
        back_populates="contrato",
        cascade="all, delete-orphan",
    )
    consumos: Mapped[list["Consumo"]] = relationship(
        back_populates="contrato",
        cascade="all, delete-orphan",
    )
