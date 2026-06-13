from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.consumo import Consumo
    from app.models.contrato import Contrato


class Fatura(TimestampMixin, Base):
    __tablename__ = "faturas"
    __table_args__ = (
        UniqueConstraint("numero_fatura", name="uq_fatura_numero"),
        UniqueConstraint(
            "contrato_id",
            "competencia",
            name="uq_fatura_contrato_competencia",
        ),
        CheckConstraint("valor_total >= 0", name="ck_fatura_valor_nao_negativo"),
        CheckConstraint(
            "status IN ('ABERTA', 'PAGA', 'VENCIDA', 'CANCELADA')",
            name="ck_fatura_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    contrato_id: Mapped[int] = mapped_column(ForeignKey("contratos.id", ondelete="RESTRICT"), nullable=False)
    numero_fatura: Mapped[str] = mapped_column(String(30), nullable=False)
    competencia: Mapped[date] = mapped_column(Date, nullable=False)
    data_emissao: Mapped[date] = mapped_column(Date, nullable=False, default=date.today)
    vencimento: Mapped[date] = mapped_column(Date, nullable=False)
    valor_total: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ABERTA")

    contrato: Mapped["Contrato"] = relationship(back_populates="faturas")
    consumos: Mapped[list["Consumo"]] = relationship(back_populates="fatura")
