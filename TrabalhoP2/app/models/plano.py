from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.contrato import Contrato


class Plano(TimestampMixin, Base):
    __tablename__ = "planos"
    __table_args__ = (
        CheckConstraint("mensalidade > 0", name="ck_plano_mensalidade_positiva"),
        CheckConstraint("franquia_gb > 0", name="ck_plano_franquia_positiva"),
        CheckConstraint(
            "status IN ('ATIVO', 'INATIVO')",
            name="ck_plano_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    descricao: Mapped[str | None] = mapped_column(String(500))
    mensalidade: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    franquia_gb: Mapped[int] = mapped_column(nullable=False)
    velocidade_mbps: Mapped[int | None] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ATIVO")

    contratos: Mapped[list["Contrato"]] = relationship(back_populates="plano")
