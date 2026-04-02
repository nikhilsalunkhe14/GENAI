"""
IAC Impact Story Factory - FastAPI Application
Main entry point with global exception handling and middleware.
"""
import logging
import sys
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from datetime import datetime

from app.core.settings import settings
from app.core.database import db_manager
from app.core.exceptions import AppException
from app.api import auth_router, stories_router

# Configure logging
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ]
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("🚀 Starting IAC Impact Story Factory...")
    await db_manager.connect()
    
    # Skip migrations for now to avoid connection issues
    logger.info("ℹ Skipping migrations for debugging")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down...")
    await db_manager.disconnect()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="High-performance AI-powered impact story generation platform",
    lifespan=lifespan,
)

# CORS Middleware - More specific for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3000/", "http://127.0.0.1:3000/", "*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "HEAD", "PATCH"],
    allow_headers=["*"],
    expose_headers=["Authorization", "Content-Type", "X-Requested-With"],
)

@app.get("/health")
async def health_check() -> dict:
    """
    Health check endpoint.
    Verifies database and API connectivity.
    """
    db_healthy = await db_manager.health_check()
    
    # Check OpenAI connectivity
    from app.services.story_generation import story_service
    openai_healthy = await story_service.validate_api_connectivity()
    
    overall_health = db_healthy and openai_healthy
    status_code = "healthy" if overall_health else "degraded"
    
    return {
        "status": status_code,
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "database": "connected" if db_healthy else "disconnected",
            "openai": "connected" if openai_healthy else "disconnected",
        },
    }

@app.options("/api/{path:path}")
async def preflight_handler(request: Request):
    """Handle CORS preflight requests."""
    return JSONResponse(
        content={"message": "CORS preflight successful"},
        status_code=200
    )

# include API routers
app.include_router(auth_router)
app.include_router(stories_router)

# old inline route definitions have been removed and migrated to individual router modules