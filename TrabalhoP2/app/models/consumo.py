from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.contrato import Contrato
    from app.models.fatura import Fatura


class Consumo(TimestampMixin, Base):
    __tablename__ = "consumos"
    __table_args__ = (
        UniqueConstraint(
            "contrato_id",
            "data_consumo",
            "tipo",
            name="uq_consumo_evento",
        ),
        CheckConstraint("quantidade > 0", name="ck_consumo_quantidade_positiva"),
        CheckConstraint("valor_unitario >= 0", name="ck_consumo_valor_unitario_nao_negativo"),
        CheckConstraint("valor_total >= 0", name="ck_consumo_valor_total_nao_negativo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    contrato_id: Mapped[int] = mapped_column(ForeignKey("contratos.id", ondelete="CASCADE"), nullable=False)
    fatura_id: Mapped[int | None] = mapped_column(ForeignKey("faturas.id", ondelete="SET NULL"))
    data_consumo: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    tipo: Mapped[str] = mapped_column(String(50), nullable=False)
    quantidade: Mapped[float] = mapped_column(Numeric(12, 3), nullable=False)
    unidade: Mapped[str] = mapped_column(String(20), nullable=False)
    valor_unitario: Mapped[float] = mapped_column(Numeric(10, 4), nullable=False)
    valor_total: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)

    contrato: Mapped["Contrato"] = relationship(back_populates="consumos")
    fatura: Mapped["Fatura | None"] = relationship(back_populates="consumos")
