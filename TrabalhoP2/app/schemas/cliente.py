from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import EmailStr, Field

from app.schemas.base import IdSchema, SchemaBase, TimestampSchema


ClienteStatus = Literal["ATIVO", "INATIVO", "BLOQUEADO"]


class ClienteBase(SchemaBase):
    nome: str = Field(min_length=3, max_length=150)
    cpf: str = Field(min_length=11, max_length=11)
    email: EmailStr
    telefone: str | None = Field(default=None, max_length=20)
    data_nascimento: date | None = None
    status: ClienteStatus = "ATIVO"


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(SchemaBase):
    nome: str | None = Field(default=None, min_length=3, max_length=150)
    email: EmailStr | None = None
    telefone: str | None = Field(default=None, max_length=20)
    data_nascimento: date | None = None
    status: ClienteStatus | None = None


class ClienteRead(TimestampSchema, IdSchema, ClienteBase):
    pass
