# app/main.py
from fastapi import FastAPI
from app.api.v1.risk_endpoints import router as risk_router
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)
    app.include_router(risk_router)
    return app


app = create_app()
