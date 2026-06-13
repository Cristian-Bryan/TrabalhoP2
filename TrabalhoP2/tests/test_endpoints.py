from __future__ import annotations

from datetime import date

from app.models.cliente import Cliente
from app.models.contrato import Contrato


def seed_clientes(db_session):
    clientes = [
        Cliente(nome="Alice", cpf="11111111111", email="alice@example.com", status="ATIVO"),
        Cliente(nome="Bruno", cpf="22222222222", email="bruno@example.com", status="INATIVO"),
        Cliente(nome="Carla", cpf="33333333333", email="carla@example.com", status="ATIVO"),
    ]
    db_session.add_all(clientes)
    db_session.commit()
    return clientes


def seed_contrato_para_filtro(db_session):
    cliente = Cliente(nome="Filtro", cpf="44444444444", email="filtro@example.com", status="ATIVO")
    plano = __import__("app.models.plano", fromlist=["Plano"]).Plano(
        nome="Plano Filtro",
        mensalidade=59.9,
        franquia_gb=5,
        status="ATIVO",
    )
    db_session.add_all([cliente, plano])
    db_session.commit()
    contrato = Contrato(
        numero_contrato="CON-FILTRO",
        cliente_id=cliente.id,
        plano_id=plano.id,
        data_inicio=date(2026, 6, 1),
        status="ATIVO",
    )
    db_session.add(contrato)
    db_session.commit()
    return cliente, plano, contrato


def seed_cliente_e_plano(db_session):
    cliente = Cliente(nome="Padrao", cpf="55555555555", email="padrao@example.com", status="ATIVO")
    plano = __import__("app.models.plano", fromlist=["Plano"]).Plano(
        nome="Plano Padrão",
        mensalidade=59.9,
        franquia_gb=5,
        status="ATIVO",
    )
    db_session.add_all([cliente, plano])
    db_session.commit()
    db_session.refresh(cliente)
    db_session.refresh(plano)
    return cliente, plano


def test_endpoint_com_paginacao(client, db_session):
    seed_clientes(db_session)

    response = client.get("/clientes?skip=1&limit=1")

    assert response.status_code == 200
    body = response.json()
    assert body["skip"] == 1
    assert body["limit"] == 1
    assert body["total"] == 3
    assert len(body["items"]) == 1


def test_endpoint_com_filtros(client, db_session):
    seed_contrato_para_filtro(db_session)

    response = client.get("/contratos?numero_contrato=FILTRO&status=ATIVO")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert len(body["items"]) == 1
    assert body["items"][0]["numero_contrato"] == "CON-FILTRO"


def test_erro_not_found_padronizado(client):
    response = client.get("/clientes/999")

    assert response.status_code == 404
    body = response.json()
    assert body["error"] == "NOT_FOUND"
    assert body["message"] == "cliente não encontrado"


def test_erro_validacao_padronizado(client):
    response = client.post("/clientes", json={"nome": "A", "cpf": "123", "email": "invalido"})

    assert response.status_code == 422
    body = response.json()
    assert body["error"] == "VALIDATION_ERROR"
    assert body["message"] == "Dados inválidos"
    assert isinstance(body["details"], list)


def test_erro_de_negocio_padronizado(client, db_session):
    cliente, plano = seed_cliente_e_plano(db_session)
    payload = {
        "numero_contrato": "CON-XYZ",
        "cliente_id": cliente.id,
        "plano_id": plano.id,
        "data_inicio": "2026-06-01",
    }

    primeira_resposta = client.post("/contratos", json=payload)
    assert primeira_resposta.status_code == 201

    segunda_resposta = client.post("/contratos", json=payload)
    assert segunda_resposta.status_code == 409
    body = segunda_resposta.json()
    assert body["error"] == "DUPLICATE_ERROR"
    assert "contrato" in body["message"]
