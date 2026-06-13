from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.contrato import Contrato
from app.schemas.contrato import ContratoCreate, ContratoRead, ContratoUpdate
from app.services.contrato import criar_contrato, suspender_contrato
from app.services.exceptions import InvalidStateError
from app.routers._common import make_page, pagination_params


router = APIRouter(prefix="/contratos", tags=["contratos"])


@router.get("", response_model=dict)
def listar_contratos(
    skip_limit: tuple[int, int] = Depends(pagination_params),
    cliente_id: int | None = Query(default=None),
    plano_id: int | None = Query(default=None),
    status_contrato: str | None = Query(default=None, alias="status"),
    numero_contrato: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    skip, limit = skip_limit
    query = db.query(Contrato)
    if cliente_id is not None:
        query = query.filter(Contrato.cliente_id == cliente_id)
    if plano_id is not None:
        query = query.filter(Contrato.plano_id == plano_id)
    if status_contrato:
        query = query.filter(Contrato.status == status_contrato)
    if numero_contrato:
        query = query.filter(Contrato.numero_contrato.ilike(f"%{numero_contrato}%"))
    total = query.count()
    items = query.order_by(Contrato.id.desc()).offset(skip).limit(limit).all()
    return make_page(items, total, skip, limit)


@router.get("/{contrato_id}", response_model=ContratoRead)
def obter_contrato(contrato_id: int, db: Session = Depends(get_db)):
    contrato = db.get(Contrato, contrato_id)
    if contrato is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="contrato não encontrado")
    return contrato


@router.post("", response_model=ContratoRead, status_code=status.HTTP_201_CREATED)
def criar_novo_contrato(payload: ContratoCreate, db: Session = Depends(get_db)):
    return criar_contrato(db, payload)


@router.patch("/{contrato_id}", response_model=ContratoRead)
def atualizar_contrato(contrato_id: int, payload: ContratoUpdate, db: Session = Depends(get_db)):
    contrato = db.get(Contrato, contrato_id)
    if contrato is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="contrato não encontrado")
    if payload.status is not None and payload.status != contrato.status:
        raise InvalidStateError(
            "alteração de status deve usar a transição dedicada",
            {"contrato_id": contrato_id, "status_atual": contrato.status, "status_solicitado": payload.status},
        )
    for field, value in payload.model_dump(exclude_unset=True).items():
        if field == "status":
            continue
        setattr(contrato, field, value)
    db.commit()
    db.refresh(contrato)
    return contrato


@router.post("/{contrato_id}/suspender", response_model=ContratoRead)
def suspender(contrato_id: int, db: Session = Depends(get_db)):
    return suspender_contrato(db, contrato_id)


@router.delete("/{contrato_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_contrato(contrato_id: int, db: Session = Depends(get_db)):
    contrato = db.get(Contrato, contrato_id)
    if contrato is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="contrato não encontrado")
    db.delete(contrato)
    db.commit()
