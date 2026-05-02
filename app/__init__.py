import os
import logging

from fastapi import FastAPI
from sqlmodel import SQLModel

from app import config as app_config
from app.dependencies import engine
from app.middleware import setup_middleware
from app.routes import api_router

logging.basicConfig(
    level=getattr(logging, app_config.LOG_LEVEL.upper(), logging.INFO),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(
        title="Hotel RM API - v8.0 (Multi-Hotel)",
        description="API complète pour la gestion des données hôtelières et la simulation tarifaire.",
    )

    setup_middleware(app)
    app.include_router(api_router)

    @app.on_event("startup")
    def on_startup():
        SQLModel.metadata.create_all(engine)
        os.makedirs(app_config.DATA_DIR, exist_ok=True)
        logger.info("Application démarrée avec succès")

    @app.get("/", tags=["Status"])
    def read_root():
        from datetime import datetime
        return {
            "status": "Hotel RM API v8.0 is running",
            "timestamp": datetime.now().isoformat(),
        }

    @app.get("/health", tags=["Status"])
    def health_check():
        from datetime import datetime
        from sqlmodel import Session, select
        from app.models import Hotel

        try:
            with Session(engine) as session:
                session.exec(select(Hotel).limit(1))
            db_status = "healthy"
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            db_status = "unhealthy"

        return {
            "status": "ok",
            "timestamp": datetime.now().isoformat(),
            "database": db_status,
            "version": "8.0",
        }

    return app
