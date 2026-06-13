from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import Field, model_validator

from app.schemas.base import IdSchema, SchemaBase, TimestampSchema


FaturaStatus = Literal["ABERTA", "PAGA", "VENCIDA", "CANCELADA"]


class FaturaBase(SchemaBase):
    contrato_id: int
    numero_fatura: str = Field(min_length=1, max_length=30)
    competencia: date
    data_emissao: date
    vencimento: date
    valor_total: float = Field(ge=0)
    status: FaturaStatus = "ABERTA"

    @model_validator(mode="after")
    def validar_datas(self):
        if self.vencimento < self.data_emissao:
            raise ValueError("vencimento deve ser maior ou igual a data_emissao")
        return self


class FaturaCreate(FaturaBase):
    pass


class FaturaUpdate(SchemaBase):
    contrato_id: int | None = None
    numero_fatura: str | None = Field(default=None, min_length=1, max_length=30)
    competencia: date | None = None
    data_emissao: date | None = None
    vencimento: date | None = None
    valor_total: float | None = Field(default=None, ge=0)
    status: FaturaStatus | None = None


class FaturaRead(TimestampSchema, IdSchema, FaturaBase):
    pass
