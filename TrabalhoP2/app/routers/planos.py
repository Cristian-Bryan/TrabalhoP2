from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.plano import Plano
from app.schemas.plano import PlanoCreate, PlanoRead, PlanoUpdate
from app.routers._common import make_page, pagination_params


router = APIRouter(prefix="/planos", tags=["planos"])


@router.get("", response_model=dict)
def listar_planos(
    skip_limit: tuple[int, int] = Depends(pagination_params),
    nome: str | None = Query(default=None),
    status_plano: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    skip, limit = skip_limit
    query = db.query(Plano)
    if nome:
        query = query.filter(Plano.nome.ilike(f"%{nome}%"))
    if status_plano:
        query = query.filter(Plano.status == status_plano)
    total = query.count()
    items = query.order_by(Plano.id.desc()).offset(skip).limit(limit).all()
    return make_page(items, total, skip, limit)


@router.get("/{plano_id}", response_model=PlanoRead)
def obter_plano(plano_id: int, db: Session = Depends(get_db)):
    plano = db.get(Plano, plano_id)
    if plano is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="plano não encontrado")
    return plano


@router.post("", response_model=PlanoRead, status_code=status.HTTP_201_CREATED)
def criar_plano(payload: PlanoCreate, db: Session = Depends(get_db)):
    plano = Plano(**payload.model_dump())
    db.add(plano)
    db.commit()
    db.refresh(plano)
    return plano


@router.patch("/{plano_id}", response_model=PlanoRead)
def atualizar_plano(plano_id: int, payload: PlanoUpdate, db: Session = Depends(get_db)):
    plano = db.get(Plano, plano_id)
    if plano is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="plano não encontrado")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(plano, field, value)
    db.commit()
    db.refresh(plano)
    return plano


@router.delete("/{plano_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_plano(plano_id: int, db: Session = Depends(get_db)):
    plano = db.get(Plano, plano_id)
    if plano is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="plano não encontrado")
    db.delete(plano)
    db.commit()
