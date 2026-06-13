from app.routers.clientes import router as clientes_router
from app.routers.consumo import router as consumo_router
from app.routers.contratos import router as contratos_router
from app.routers.faturas import router as faturas_router
from app.routers.planos import router as planos_router


routers = [
    clientes_router,
    planos_router,
    contratos_router,
    faturas_router,
    consumo_router,
]
