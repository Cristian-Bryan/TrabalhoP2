from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.contrato import Contrato
from app.schemas.contrato import ContratoCreate
from app.services.exceptions import InvalidStateError, NotFoundError
from app.services._utils import ensure_unique_contract, get_cliente, get_plano


def criar_contrato(db: Session, payload: ContratoCreate) -> Contrato:
    get_cliente(db, payload.cliente_id)
    get_plano(db, payload.plano_id)
    ensure_unique_contract(db, payload.numero_contrato, payload.cliente_id)

    contrato = Contrato(
        numero_contrato=payload.numero_contrato,
        cliente_id=payload.cliente_id,
        plano_id=payload.plano_id,
        data_inicio=payload.data_inicio,
        data_fim=payload.data_fim,
        status=payload.status,
    )
    db.add(contrato)
    db.commit()
    db.refresh(contrato)
    return contrato


def suspender_contrato(db: Session, contrato_id: int) -> Contrato:
    contrato = db.get(Contrato, contrato_id)
    if contrato is None:
        raise NotFoundError("contrato não encontrado", {"contrato_id": contrato_id})
    if contrato.status != "ATIVO":
        raise InvalidStateError(
            "somente contratos ativos podem ser suspensos",
            {"contrato_id": contrato_id, "status_atual": contrato.status},
        )
    contrato.status = "SUSPENSO"
    db.commit()
    db.refresh(contrato)
    return contrato

