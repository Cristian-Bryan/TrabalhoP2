from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.cliente import Cliente
from app.schemas.cliente import ClienteCreate, ClienteRead, ClienteUpdate
from app.routers._common import make_page, pagination_params


router = APIRouter(prefix="/clientes", tags=["clientes"])


@router.get("", response_model=dict)
def listar_clientes(
    skip_limit: tuple[int, int] = Depends(pagination_params),
    nome: str | None = Query(default=None),
    cpf: str | None = Query(default=None),
    email: str | None = Query(default=None),
    status_cliente: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    skip, limit = skip_limit
    query = db.query(Cliente)
    if nome:
        query = query.filter(Cliente.nome.ilike(f"%{nome}%"))
    if cpf:
        query = query.filter(Cliente.cpf == cpf)
    if email:
        query = query.filter(Cliente.email.ilike(f"%{email}%"))
    if status_cliente:
        query = query.filter(Cliente.status == status_cliente)
    total = query.count()
    items = query.order_by(Cliente.id.desc()).offset(skip).limit(limit).all()
    return make_page(items, total, skip, limit)


@router.get("/{cliente_id}", response_model=ClienteRead)
def obter_cliente(cliente_id: int, db: Session = Depends(get_db)):
    cliente = db.get(Cliente, cliente_id)
    if cliente is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="cliente não encontrado")
    return cliente


@router.post("", response_model=ClienteRead, status_code=status.HTTP_201_CREATED)
def criar_cliente(payload: ClienteCreate, db: Session = Depends(get_db)):
    cliente = Cliente(**payload.model_dump())
    db.add(cliente)
    db.commit()
    db.refresh(cliente)
    return cliente


@router.patch("/{cliente_id}", response_model=ClienteRead)
def atualizar_cliente(cliente_id: int, payload: ClienteUpdate, db: Session = Depends(get_db)):
    cliente = db.get(Cliente, cliente_id)
    if cliente is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="cliente não encontrado")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(cliente, field, value)
    db.commit()
    db.refresh(cliente)
    return cliente


@router.delete("/{cliente_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_cliente(cliente_id: int, db: Session = Depends(get_db)):
    cliente = db.get(Cliente, cliente_id)
    if cliente is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="cliente não encontrado")
    db.delete(cliente)
    db.commit()
