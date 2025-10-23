import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import analyze, export, status, websocket
from app.core.config import get_settings
from app.core.logging_config import setup_logging
from app.core.middleware import ErrorHandlerMiddleware

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup initiated")
    
    settings = get_settings()
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Debug mode: {settings.debug}")
    
    yield
    
    logger.info("Application shutdown initiated")
    logger.info("Cleaning up resources...")


def create_app() -> FastAPI:
    setup_logging()
    
    settings = get_settings()
    
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
    )
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=settings.cors_allow_credentials,
        allow_methods=settings.cors_allow_methods,
        allow_headers=settings.cors_allow_headers,
    )
    
    app.add_middleware(ErrorHandlerMiddleware)
    
    app.include_router(analyze.router, prefix=settings.api_prefix, tags=["analyze"])
    app.include_router(status.router, prefix=settings.api_prefix, tags=["status"])
    app.include_router(export.router, prefix=settings.api_prefix, tags=["export"])
    app.include_router(websocket.router, tags=["websocket"])
    
    @app.get("/")
    async def root():
        return {
            "app": settings.app_name,
            "version": settings.app_version,
            "status": "running",
        }
    
    @app.get("/health")
    async def health():
        return {"status": "healthy"}
    
    return app


app = create_app()
