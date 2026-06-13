from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.consumo import Consumo
from app.schemas.consumo import ConsumoCreate, ConsumoRead, ConsumoUpdate
from app.services.consumo import registrar_consumo
from app.routers._common import make_page, pagination_params


router = APIRouter(prefix="/consumos", tags=["consumos"])


@router.get("", response_model=dict)
def listar_consumos(
    skip_limit: tuple[int, int] = Depends(pagination_params),
    contrato_id: int | None = Query(default=None),
    fatura_id: int | None = Query(default=None),
    tipo: str | None = Query(default=None),
    inicio: datetime | None = Query(default=None),
    fim: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
):
    skip, limit = skip_limit
    query = db.query(Consumo)
    if contrato_id is not None:
        query = query.filter(Consumo.contrato_id == contrato_id)
    if fatura_id is not None:
        query = query.filter(Consumo.fatura_id == fatura_id)
    if tipo:
        query = query.filter(Consumo.tipo.ilike(f"%{tipo}%"))
    if inicio is not None:
        query = query.filter(Consumo.data_consumo >= inicio)
    if fim is not None:
        query = query.filter(Consumo.data_consumo <= fim)
    total = query.count()
    items = query.order_by(Consumo.id.desc()).offset(skip).limit(limit).all()
    return make_page(items, total, skip, limit)


@router.get("/{consumo_id}", response_model=ConsumoRead)
def obter_consumo(consumo_id: int, db: Session = Depends(get_db)):
    consumo = db.get(Consumo, consumo_id)
    if consumo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="consumo não encontrado")
    return consumo


@router.post("", response_model=ConsumoRead, status_code=status.HTTP_201_CREATED)
def criar_consumo(payload: ConsumoCreate, db: Session = Depends(get_db)):
    return registrar_consumo(db, payload)


@router.patch("/{consumo_id}", response_model=ConsumoRead)
def atualizar_consumo(consumo_id: int, payload: ConsumoUpdate, db: Session = Depends(get_db)):
    consumo = db.get(Consumo, consumo_id)
    if consumo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="consumo não encontrado")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(consumo, field, value)
    db.commit()
    db.refresh(consumo)
    return consumo


@router.delete("/{consumo_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_consumo(consumo_id: int, db: Session = Depends(get_db)):
    consumo = db.get(Consumo, consumo_id)
    if consumo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="consumo não encontrado")
    db.delete(consumo)
    db.commit()
