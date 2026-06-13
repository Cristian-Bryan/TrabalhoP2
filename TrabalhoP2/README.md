# Sistema de Gestão de Planos de Telefonia Móvel

API REST para administrar clientes, planos, contratos, faturas e consumo de telefonia. O domínio foi escolhido porque permite relacionamentos não triviais, estados de ciclo de vida e regras de negócio dependentes de contexto.

## Modelo de Domínio

- Cliente: pessoa contratante do serviço.
- Plano: oferta comercial com mensalidade e franquia.
- Contrato: vínculo entre cliente e plano.
- Fatura: cobrança mensal associada ao contrato.
- Consumo: eventos de uso vinculados ao contrato e, quando aplicável, a uma fatura.
- Contratos_Historico: trilha de auditoria das transições de status do contrato.

## Diagrama ER

```text
Cliente (1) ---- (N) Contrato (N) ---- (1) Plano
                     |   |
                     |   ├---- (N) Fatura
                     |   └---- (N) Consumo
                     |
                     └---- (N) Contratos_Historico
```

## Estados

### Contrato

```text
ATIVO -> SUSPENSO -> ATIVO -> CANCELADO
          |                   |
          └-------------------┘

CANCELADO = terminal
```

### Fatura

```text
ABERTA -> VENCIDA -> PAGA
   |         |
   |         └---- suspende o contrato automaticamente
   └---- PAGA

PAGA e CANCELADA = terminais
```

## Regras de Negócio

| Identificador | Nome | Gatilho | Pré-condição | Ação | Violação |
| --- | --- | --- | --- | --- | --- |
| RN-001 | Contrato ativo único por cliente/plano | Criar contrato | Cliente já possui contrato ativo para o mesmo cenário | Bloquear a criação | `409 DUPLICATE_ERROR` com mensagem informativa |
| RN-002 | Consumo não pode ocorrer em contrato suspenso | Registrar consumo | Contrato está `SUSPENSO` | Rejeitar operação | `409 INVALID_STATE` |
| RN-003 | Fatura vencida suspende contrato | Processar vencidas | Existe fatura `ABERTA` com vencimento expirado | Marcar fatura como `VENCIDA` e suspender contrato | `200` com atualização automática |
| RN-004 | Contrato cancelado bloqueia novas faturas | Gerar fatura | Contrato está `CANCELADO` | Rejeitar geração | `409 INVALID_STATE` |
| RN-005 | Excedente vira cobrança adicional | Registrar consumo | Uso acumulado acima da franquia | Criar fatura complementar sem franquia negativa | `201` com nova fatura quando necessário |

## Cenários de Borda

1. Contrato cancelado com faturas pendentes: as faturas permanecem registradas, mas novas cobranças deixam de ser geradas.
2. Consumo acima da franquia: o saldo não fica negativo; o excedente vira cobrança adicional derivada.
3. Tentativa de alterar o status do contrato via `PATCH`: a alteração é bloqueada e a transição deve usar a operação dedicada de suspensão.

## Decisões de Design

1. O contrato é a entidade central porque conecta cliente, plano, faturas e consumo.
2. Regras simples de formato ficam em Pydantic; regras que dependem do banco ou do estado atual ficam em services.
3. A API usa Alembic com migrations incrementais para contar a evolução do schema.
4. Erros são padronizados com `error`, `message` e `details` para facilitar consumo pelo cliente.
5. A transição de estado do contrato é feita por endpoint dedicado, evitando que o `PATCH` geral contorne a regra.

## Erros Padronizados

Exemplo:

```json
{
  "error": "DUPLICATE_ERROR",
  "message": "já existe um contrato com esse número",
  "details": {
    "numero_contrato": "CON-001"
  }
}
```

## Como Rodar Localmente

```bash
docker compose up --build
```

- API: `http://localhost:8000/docs`
- Banco: PostgreSQL na porta 5432
- Adminer: `http://localhost:8080`

### Migrations

```bash
docker compose run api alembic upgrade head
```

### Testes

```bash
docker compose run api pytest
```