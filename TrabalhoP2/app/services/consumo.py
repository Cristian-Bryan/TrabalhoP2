from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models.consumo import Consumo
from app.models.fatura import Fatura
from app.schemas.consumo import ConsumoCreate
from app.services._utils import consumo_mensal_em_gb, consumo_para_gb, get_active_contract
from app.services.exceptions import DuplicateError, InvalidStateError


def registrar_consumo(db: Session, payload: ConsumoCreate) -> Consumo:
    contrato = get_active_contract(db, payload.contrato_id)

    novo_consumo_gb = consumo_para_gb(payload.quantidade, payload.unidade)
    consumo_atual_gb = consumo_mensal_em_gb(db, contrato.id, payload.data_consumo)
    franquia_gb = float(contrato.plano.franquia_gb)

    duplicado = (
        db.query(Consumo)
        .filter(Consumo.contrato_id == payload.contrato_id)
        .filter(Consumo.data_consumo == payload.data_consumo)
        .filter(Consumo.tipo == payload.tipo)
        .first()
    )
    if duplicado is not None:
        raise DuplicateError(
            "já existe um consumo igual para este contrato e data",
            {"contrato_id": payload.contrato_id, "data_consumo": payload.data_consumo.isoformat(), "tipo": payload.tipo},
        )

    consumo = Consumo(
        contrato_id=payload.contrato_id,
        fatura_id=payload.fatura_id,
        data_consumo=payload.data_consumo,
        tipo=payload.tipo,
        quantidade=payload.quantidade,
        unidade=payload.unidade,
        valor_unitario=payload.valor_unitario,
        valor_total=payload.valor_total,
    )
    db.add(consumo)

    consumo_total_gb = consumo_atual_gb + novo_consumo_gb
    if consumo_total_gb > franquia_gb:
        competencia = payload.data_consumo.date().replace(day=1)
        existe_cobranca = (
            db.query(Fatura)
            .filter(Fatura.contrato_id == contrato.id)
            .filter(Fatura.competencia == competencia)
            .first()
        )
        if existe_cobranca is None:
            cobranca = Fatura(
                contrato_id=contrato.id,
                numero_fatura=f"{contrato.numero_contrato}-EXC-{payload.data_consumo:%Y%m%d%H%M%S}",
                competencia=competencia,
                data_emissao=date.today(),
                vencimento=date.today() + timedelta(days=7),
                valor_total=float(payload.valor_total),
                status="ABERTA",
            )
            db.add(cobranca)

    db.commit()
    db.refresh(consumo)
    return consumo
