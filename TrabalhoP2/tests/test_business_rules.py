from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest

from app.models.cliente import Cliente
from app.models.consumo import Consumo
from app.models.contrato import Contrato
from app.models.fatura import Fatura
from app.models.plano import Plano
from app.schemas.consumo import ConsumoCreate
from app.schemas.contrato import ContratoCreate
from app.services.consumo import registrar_consumo
from app.services.contrato import criar_contrato, suspender_contrato
from app.services.exceptions import DuplicateError, InvalidStateError
from app.services.fatura import gerar_fatura, processar_faturas_vencidas


def seed_cliente_plano(db_session, *, cpf: str = "12345678901", plano_nome: str = "Plano 10GB", franquia: int = 10):
    cliente = Cliente(
        nome="Cliente Teste",
        cpf=cpf,
        email=f"{cpf}@example.com",
        status="ATIVO",
    )
    plano = Plano(
        nome=plano_nome,
        mensalidade=99.90,
        franquia_gb=franquia,
        status="ATIVO",
    )
    db_session.add_all([cliente, plano])
    db_session.commit()
    db_session.refresh(cliente)
    db_session.refresh(plano)
    return cliente, plano


def test_criacao_de_contrato_valido(db_session):
    cliente, plano = seed_cliente_plano(db_session)

    contrato = criar_contrato(
        db_session,
        ContratoCreate(
            numero_contrato="CON-001",
            cliente_id=cliente.id,
            plano_id=plano.id,
            data_inicio=date(2026, 6, 1),
        ),
    )

    assert contrato.id is not None
    assert contrato.status == "ATIVO"
    assert db_session.query(Contrato).count() == 1


def test_tentativa_de_contrato_duplicado(db_session):
    cliente, plano = seed_cliente_plano(db_session)

    criar_contrato(
        db_session,
        ContratoCreate(
            numero_contrato="CON-001",
            cliente_id=cliente.id,
            plano_id=plano.id,
            data_inicio=date(2026, 6, 1),
        ),
    )

    with pytest.raises(DuplicateError):
        criar_contrato(
            db_session,
            ContratoCreate(
                numero_contrato="CON-001",
                cliente_id=cliente.id,
                plano_id=plano.id,
                data_inicio=date(2026, 6, 2),
            ),
        )


def test_consumo_dentro_da_franquia(db_session):
    cliente, plano = seed_cliente_plano(db_session, franquia=10)
    contrato = criar_contrato(
        db_session,
        ContratoCreate(
            numero_contrato="CON-002",
            cliente_id=cliente.id,
            plano_id=plano.id,
            data_inicio=date(2026, 6, 1),
        ),
    )

    consumo = registrar_consumo(
        db_session,
        ConsumoCreate(
            contrato_id=contrato.id,
            fatura_id=None,
            data_consumo=datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc),
            tipo="dados",
            quantidade=2,
            unidade="GB",
            valor_unitario=0,
            valor_total=0,
        ),
    )

    assert consumo.id is not None
    assert db_session.query(Fatura).count() == 0


def test_consumo_excedente_gera_cobranca(db_session):
    cliente, plano = seed_cliente_plano(db_session, franquia=1)
    contrato = criar_contrato(
        db_session,
        ContratoCreate(
            numero_contrato="CON-003",
            cliente_id=cliente.id,
            plano_id=plano.id,
            data_inicio=date(2026, 6, 1),
        ),
    )

    registrar_consumo(
        db_session,
        ConsumoCreate(
            contrato_id=contrato.id,
            fatura_id=None,
            data_consumo=datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc),
            tipo="dados",
            quantidade=1536,
            unidade="MB",
            valor_unitario=0.20,
            valor_total=30.00,
        ),
    )

    cobrancas = db_session.query(Fatura).all()
    assert len(cobrancas) == 1
    assert cobrancas[0].status == "ABERTA"


def test_consumo_em_contrato_suspenso_gera_erro(db_session):
    cliente, plano = seed_cliente_plano(db_session)
    contrato = criar_contrato(
        db_session,
        ContratoCreate(
            numero_contrato="CON-004",
            cliente_id=cliente.id,
            plano_id=plano.id,
            data_inicio=date(2026, 6, 1),
        ),
    )
    contrato.status = "SUSPENSO"
    db_session.commit()

    with pytest.raises(InvalidStateError):
        registrar_consumo(
            db_session,
            ConsumoCreate(
                contrato_id=contrato.id,
                fatura_id=None,
                data_consumo=datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc),
                tipo="dados",
                quantidade=1,
                unidade="GB",
                valor_unitario=0,
                valor_total=0,
            ),
        )


def test_fatura_vencida_suspende_contrato(db_session):
    cliente, plano = seed_cliente_plano(db_session)
    contrato = criar_contrato(
        db_session,
        ContratoCreate(
            numero_contrato="CON-005",
            cliente_id=cliente.id,
            plano_id=plano.id,
            data_inicio=date(2026, 6, 1),
        ),
    )
    fatura = Fatura(
        contrato_id=contrato.id,
        numero_fatura="FAT-001",
        competencia=date(2026, 6, 1),
        data_emissao=date(2026, 6, 1),
        vencimento=date(2026, 6, 5),
        valor_total=99.90,
        status="ABERTA",
    )
    db_session.add(fatura)
    db_session.commit()

    afetados = processar_faturas_vencidas(db_session, hoje=date(2026, 6, 10))

    db_session.refresh(fatura)
    db_session.refresh(contrato)
    assert afetados == 1
    assert fatura.status == "VENCIDA"
    assert contrato.status == "SUSPENSO"


def test_cancelamento_impede_novas_faturas(db_session):
    cliente, plano = seed_cliente_plano(db_session)
    contrato = criar_contrato(
        db_session,
        ContratoCreate(
            numero_contrato="CON-006",
            cliente_id=cliente.id,
            plano_id=plano.id,
            data_inicio=date(2026, 6, 1),
        ),
    )
    contrato.status = "CANCELADO"
    db_session.commit()

    with pytest.raises(InvalidStateError):
        gerar_fatura(db_session, contrato.id, competencia=date(2026, 6, 1))


def test_transicao_de_estado_invalida(db_session):
    cliente, plano = seed_cliente_plano(db_session)
    contrato = criar_contrato(
        db_session,
        ContratoCreate(
            numero_contrato="CON-007",
            cliente_id=cliente.id,
            plano_id=plano.id,
            data_inicio=date(2026, 6, 1),
        ),
    )

    suspender_contrato(db_session, contrato.id)

    with pytest.raises(InvalidStateError):
        suspender_contrato(db_session, contrato.id)
