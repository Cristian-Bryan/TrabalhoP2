from __future__ import annotations

from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from app.models.consumo import Consumo
from app.models.fatura import Fatura
from app.models.contrato import Contrato
from app.services._utils import get_active_contract, get_fatura_por_competencia, month_bounds
from app.services.exceptions import DuplicateError, InvalidStateError


def gerar_fatura(db: Session, contrato_id: int, competencia: date | None = None) -> Fatura:
    contrato = get_active_contract(db, contrato_id)

    if contrato.status != "ATIVO":
        raise InvalidStateError("contrato precisa estar ativo para gerar fatura")

    competencia = competencia or date.today().replace(day=1)
    if get_fatura_por_competencia(db, contrato.id, competencia) is not None:
        raise DuplicateError("já existe fatura para este contrato e competência")

    referencia = datetime(competencia.year, competencia.month, 1, tzinfo=timezone.utc)
    inicio, fim = month_bounds(referencia)
    consumos = (
        db.query(Consumo)
        .filter(Consumo.contrato_id == contrato.id)
        .filter(Consumo.data_consumo >= inicio)
        .filter(Consumo.data_consumo < fim)
        .all()
    )
    consumo_total = sum(float(consumo.valor_total) for consumo in consumos if consumo.fatura_id is None)
    valor_total = float(contrato.plano.mensalidade) + consumo_total

    fatura = Fatura(
        contrato_id=contrato.id,
        numero_fatura=f"{contrato.numero_contrato}-{competencia:%Y%m}",
        competencia=competencia,
        data_emissao=date.today(),
        vencimento=date.today().replace(day=28),
        valor_total=valor_total,
        status="ABERTA",
    )
    db.add(fatura)
    db.commit()
    db.refresh(fatura)
    return fatura


def processar_faturas_vencidas(db: Session, hoje: date | None = None) -> int:
    hoje = hoje or date.today()
    faturas_vencidas = (
        db.query(Fatura)
        .filter(Fatura.status == "ABERTA")
        .filter(Fatura.vencimento < hoje)
        .all()
    )
    contratos_afetados: set[int] = set()
    for fatura in faturas_vencidas:
        fatura.status = "VENCIDA"
        contrato = db.get(Contrato, fatura.contrato_id)
        if contrato is not None and contrato.status == "ATIVO":
            contrato.status = "SUSPENSO"
            contratos_afetados.add(contrato.id)
    db.commit()
    return len(contratos_afetados)
