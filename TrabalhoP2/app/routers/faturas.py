from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.fatura import Fatura
from app.schemas.fatura import FaturaCreate, FaturaRead, FaturaUpdate
from app.services.fatura import gerar_fatura
from app.routers._common import make_page, pagination_params


router = APIRouter(prefix="/faturas", tags=["faturas"])


@router.get("", response_model=dict)
def listar_faturas(
    skip_limit: tuple[int, int] = Depends(pagination_params),
    contrato_id: int | None = Query(default=None),
    status_fatura: str | None = Query(default=None, alias="status"),
    competencia: date | None = Query(default=None),
    db: Session = Depends(get_db),
):
    skip, limit = skip_limit
    query = db.query(Fatura)
    if contrato_id is not None:
        query = query.filter(Fatura.contrato_id == contrato_id)
    if status_fatura:
        query = query.filter(Fatura.status == status_fatura)
    if competencia is not None:
        query = query.filter(Fatura.competencia == competencia)
    total = query.count()
    items = query.order_by(Fatura.id.desc()).offset(skip).limit(limit).all()
    return make_page(items, total, skip, limit)


@router.get("/{fatura_id}", response_model=FaturaRead)
def obter_fatura(fatura_id: int, db: Session = Depends(get_db)):
    fatura = db.get(Fatura, fatura_id)
    if fatura is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="fatura não encontrada")
    return fatura


@router.post("/gerar/{contrato_id}", response_model=FaturaRead, status_code=status.HTTP_201_CREATED)
def gerar(contrato_id: int, competencia: date | None = Query(default=None), db: Session = Depends(get_db)):
    return gerar_fatura(db, contrato_id, competencia)


@router.post("", response_model=FaturaRead, status_code=status.HTTP_201_CREATED)
def criar_fatura(payload: FaturaCreate, db: Session = Depends(get_db)):
    fatura = Fatura(**payload.model_dump())
    db.add(fatura)
    db.commit()
    db.refresh(fatura)
    return fatura


@router.patch("/{fatura_id}", response_model=FaturaRead)
def atualizar_fatura(fatura_id: int, payload: FaturaUpdate, db: Session = Depends(get_db)):
    fatura = db.get(Fatura, fatura_id)
    if fatura is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="fatura não encontrada")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(fatura, field, value)
    db.commit()
    db.refresh(fatura)
    return fatura


@router.delete("/{fatura_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_fatura(fatura_id: int, db: Session = Depends(get_db)):
    fatura = db.get(Fatura, fatura_id)
    if fatura is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="fatura não encontrada")
    db.delete(fatura)
    db.commit()
