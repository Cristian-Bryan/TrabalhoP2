from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import Field, ValidationInfo, field_validator, model_validator

from app.models.contrato import Contrato as ContratoModel
from app.schemas.base import IdSchema, SchemaBase, TimestampSchema


ContratoStatus = Literal["ATIVO", "SUSPENSO", "CANCELADO"]


class ContratoBase(SchemaBase):
    numero_contrato: str = Field(min_length=1, max_length=30)
    cliente_id: int
    plano_id: int
    data_inicio: date
    data_fim: date | None = None
    status: ContratoStatus = "ATIVO"

    @field_validator("numero_contrato")
    @classmethod
    def normalizar_numero_contrato(cls, value: str) -> str:
        return value.strip()

    @model_validator(mode="after")
    def validar_datas(self):
        if self.data_fim is not None and self.data_fim < self.data_inicio:
            raise ValueError("data_fim deve ser maior ou igual a data_inicio")
        return self


class ContratoCreate(ContratoBase):
    @model_validator(mode="after")
    def validar_regras_negocio(self, info: ValidationInfo):
        db = (info.context or {}).get("db")
        if db is None:
            return self

        existente = db.query(ContratoModel).filter(ContratoModel.numero_contrato == self.numero_contrato).first()
        if existente is not None:
            raise ValueError("já existe um contrato com esse número")

        contrato_ativo = (
            db.query(ContratoModel)
            .filter(ContratoModel.cliente_id == self.cliente_id)
            .filter(ContratoModel.status == "ATIVO")
            .first()
        )
        if contrato_ativo is not None and self.status == "ATIVO":
            raise ValueError("já existe um contrato ativo para este cliente")

        return self


class ContratoUpdate(SchemaBase):
    numero_contrato: str | None = Field(default=None, min_length=1, max_length=30)
    cliente_id: int | None = None
    plano_id: int | None = None
    data_inicio: date | None = None
    data_fim: date | None = None
    status: ContratoStatus | None = None

    @field_validator("numero_contrato")
    @classmethod
    def normalizar_numero_contrato(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else value


class ContratoRead(TimestampSchema, IdSchema, ContratoBase):
    pass
