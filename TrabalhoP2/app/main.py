from fastapi import FastAPI

from app.core.handlers import register_exception_handlers
from app.core.settings import get_settings
from app.routers import routers

settings = get_settings()
app = FastAPI(title="API", version="1.0.0")
app.state.settings = settings

register_exception_handlers(app)


for router in routers:
    app.include_router(router)


@app.get("/health")
def healthcheck():
    return {"status": "ok"}