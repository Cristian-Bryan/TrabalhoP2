from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.cliente import Cliente
from app.models.consumo import Consumo
from app.models.contrato import Contrato
from app.models.fatura import Fatura
from app.models.plano import Plano
from app.services.exceptions import DuplicateError, InvalidStateError, NotFoundError


def get_cliente(db: Session, cliente_id: int) -> Cliente:
    cliente = db.get(Cliente, cliente_id)
    if cliente is None:
        raise NotFoundError("cliente não encontrado", {"cliente_id": cliente_id})
    return cliente


def get_plano(db: Session, plano_id: int) -> Plano:
    plano = db.get(Plano, plano_id)
    if plano is None:
        raise NotFoundError("plano não encontrado", {"plano_id": plano_id})
    if plano.status != "ATIVO":
        raise InvalidStateError("plano inativo", {"plano_id": plano_id, "status_atual": plano.status})
    return plano


def get_contrato(db: Session, contrato_id: int) -> Contrato:
    contrato = db.get(Contrato, contrato_id)
    if contrato is None:
        raise NotFoundError("contrato não encontrado", {"contrato_id": contrato_id})
    return contrato


def get_active_contract(db: Session, contrato_id: int) -> Contrato:
    contrato = get_contrato(db, contrato_id)
    if contrato.status != "ATIVO":
        raise InvalidStateError("contrato precisa estar ativo", {"contrato_id": contrato_id, "status_atual": contrato.status})
    return contrato


def ensure_unique_contract(db: Session, numero_contrato: str, cliente_id: int) -> None:
    existente = db.query(Contrato).filter(Contrato.numero_contrato == numero_contrato).first()
    if existente is not None:
        raise DuplicateError("já existe um contrato com esse número", {"numero_contrato": numero_contrato})

    ativo = (
        db.query(Contrato)
        .filter(Contrato.cliente_id == cliente_id)
        .filter(Contrato.status == "ATIVO")
        .first()
    )
    if ativo is not None:
        raise DuplicateError(
            "já existe um contrato ativo para este cliente",
            {"cliente_id": cliente_id, "contrato_existente_id": ativo.id},
        )


def month_bounds(value: datetime | date) -> tuple[datetime, datetime]:
    if isinstance(value, date) and not isinstance(value, datetime):
        value = datetime(value.year, value.month, 1, tzinfo=timezone.utc)
    start = datetime(value.year, value.month, 1, tzinfo=value.tzinfo or timezone.utc)
    if value.month == 12:
        next_month = datetime(value.year + 1, 1, 1, tzinfo=value.tzinfo or timezone.utc)
    else:
        next_month = datetime(value.year, value.month + 1, 1, tzinfo=value.tzinfo or timezone.utc)
    return start, next_month


def consumo_para_gb(quantidade: float, unidade: str) -> float:
    unidade_normalizada = unidade.strip().upper()
    fatores = {
        "GB": 1.0,
        "MB": 1 / 1024,
        "KB": 1 / (1024 * 1024),
        "B": 1 / (1024 * 1024 * 1024),
    }
    if unidade_normalizada not in fatores:
        raise InvalidStateError("unidade de consumo inválida", {"unidade": unidade})
    return float(quantidade) * fatores[unidade_normalizada]


def consumo_mensal_em_gb(db: Session, contrato_id: int, referencia: datetime) -> float:
    inicio, fim = month_bounds(referencia)
    consumos = (
        db.query(Consumo)
        .filter(Consumo.contrato_id == contrato_id)
        .filter(Consumo.data_consumo >= inicio)
        .filter(Consumo.data_consumo < fim)
        .all()
    )
    total = 0.0
    for consumo in consumos:
        total += consumo_para_gb(consumo.quantidade, consumo.unidade)
    return total


def get_fatura_por_competencia(db: Session, contrato_id: int, competencia: date) -> Fatura | None:
    return (
        db.query(Fatura)
        .filter(Fatura.contrato_id == contrato_id)
        .filter(Fatura.competencia == competencia)
        .first()
    )


def get_fatura(db: Session, fatura_id: int) -> Fatura:
    fatura = db.get(Fatura, fatura_id)
    if fatura is None:
        raise NotFoundError("fatura não encontrada", {"fatura_id": fatura_id})
    return fatura


def get_consumo(db: Session, consumo_id: int) -> Consumo:
    consumo = db.get(Consumo, consumo_id)
    if consumo is None:
        raise NotFoundError("consumo não encontrado", {"consumo_id": consumo_id})
    return consumo
