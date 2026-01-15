"""
Main FastAPI application
sEMG to Text-to-Speech Pipeline
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os

from .config import settings
from .routes import inference, recording, users, calibration, tts

logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown"""
    logger.info("Starting sEMG Pipeline API")
    
    os.makedirs(settings.calibration_data_dir, exist_ok=True)
    os.makedirs(settings.model_storage_dir, exist_ok=True)
    os.makedirs(settings.logs_dir, exist_ok=True)
    
    logger.info(f"Storage directories initialized")
    logger.info(f"Calibration data: {settings.calibration_data_dir}")
    logger.info(f"Model storage: {settings.model_storage_dir}")
    
    yield
    
    logger.info("Shutting down sEMG Pipeline API")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(inference.router)
app.include_router(recording.router)
app.include_router(users.router)
app.include_router(calibration.router)
app.include_router(tts.router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "endpoints": {
            "inference": "/api/inference",
            "recording": "/api/recording",
            "users": "/api/users",
            "calibration": "/api/calibration",
            "tts": "/api/tts",
            "docs": "/docs",
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.app_version,
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower(),
    )
