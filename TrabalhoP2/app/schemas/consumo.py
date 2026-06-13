from __future__ import annotations

from datetime import datetime

from pydantic import Field, ValidationInfo, model_validator

from app.models.contrato import Contrato as ContratoModel
from app.schemas.base import IdSchema, SchemaBase, TimestampSchema


class ConsumoBase(SchemaBase):
    contrato_id: int
    fatura_id: int | None = None
    data_consumo: datetime
    tipo: str = Field(min_length=1, max_length=50)
    quantidade: float = Field(gt=0)
    unidade: str = Field(min_length=1, max_length=20)
    valor_unitario: float = Field(ge=0)
    valor_total: float = Field(ge=0)


class ConsumoCreate(ConsumoBase):
    @model_validator(mode="after")
    def validar_contrato_ativo(self, info: ValidationInfo):
        db = (info.context or {}).get("db")
        if db is None:
            return self

        contrato = db.query(ContratoModel).filter(ContratoModel.id == self.contrato_id).first()
        if contrato is None:
            raise ValueError("contrato não encontrado")
        if contrato.status == "SUSPENSO":
            raise ValueError("não é permitido registrar consumo em contrato suspenso")
        if contrato.status == "CANCELADO":
            raise ValueError("não é permitido registrar consumo em contrato cancelado")
        return self


class ConsumoUpdate(SchemaBase):
    contrato_id: int | None = None
    fatura_id: int | None = None
    data_consumo: datetime | None = None
    tipo: str | None = Field(default=None, min_length=1, max_length=50)
    quantidade: float | None = Field(default=None, gt=0)
    unidade: str | None = Field(default=None, min_length=1, max_length=20)
    valor_unitario: float | None = Field(default=None, ge=0)
    valor_total: float | None = Field(default=None, ge=0)


class ConsumoRead(TimestampSchema, IdSchema, ConsumoBase):
    pass
