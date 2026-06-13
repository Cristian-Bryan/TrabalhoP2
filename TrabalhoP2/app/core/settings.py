from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    database_url: str
    secret_key: str
    port: int


def get_settings() -> Settings:
    return Settings(
        database_url=os.getenv("DATABASE_URL", "postgresql+psycopg2://user:password@db:5432/meuprojeto"),
        secret_key=os.getenv("SECRET_KEY", "changeme"),
        port=int(os.getenv("PORT", "8000")),
    )