from __future__ import annotations

from typing import Literal

from pydantic import Field

from app.schemas.base import IdSchema, SchemaBase, TimestampSchema


PlanoStatus = Literal["ATIVO", "INATIVO"]


class PlanoBase(SchemaBase):
    nome: str = Field(min_length=3, max_length=120)
    descricao: str | None = Field(default=None, max_length=500)
    mensalidade: float = Field(gt=0)
    franquia_gb: int = Field(gt=0)
    velocidade_mbps: int | None = Field(default=None, gt=0)
    status: PlanoStatus = "ATIVO"


class PlanoCreate(PlanoBase):
    pass


class PlanoUpdate(SchemaBase):
    nome: str | None = Field(default=None, min_length=3, max_length=120)
    descricao: str | None = Field(default=None, max_length=500)
    mensalidade: float | None = Field(default=None, gt=0)
    franquia_gb: int | None = Field(default=None, gt=0)
    velocidade_mbps: int | None = Field(default=None, gt=0)
    status: PlanoStatus | None = None


class PlanoRead(TimestampSchema, IdSchema, PlanoBase):
    pass
