from __future__ import annotations

from collections.abc import Sequence

from fastapi import Query
from fastapi.encoders import jsonable_encoder


def pagination_params(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> tuple[int, int]:
    return skip, limit


def make_page(items: Sequence, total: int, skip: int, limit: int) -> dict:
    return {
        "items": jsonable_encoder(list(items)),
        "total": total,
        "skip": skip,
        "limit": limit,
    }
