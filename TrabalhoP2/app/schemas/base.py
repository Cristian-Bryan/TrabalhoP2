from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class SchemaBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TimestampSchema(SchemaBase):
    created_at: datetime
    updated_at: datetime


class IdSchema(SchemaBase):
    id: int


class MoneySchema(SchemaBase):
    valor: Decimal
