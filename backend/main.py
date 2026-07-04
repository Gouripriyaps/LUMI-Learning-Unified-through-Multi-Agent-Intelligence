"""
LUMI Backend — FastAPI Application Entry Point
"""

import os
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load .env before anything else
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

from backend.config import get_settings
from backend.observability.logger import setup_logging
from backend.database.migrations import create_tables
from backend.api.routes import router
from backend.api.websocket import get_ws_manager
from backend.observability.tracer import get_tracer

logger = logging.getLogger("lumi.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    # --- STARTUP ---
    setup_logging()
    logger.info("🚀 LUMI Backend starting up...")

    settings = get_settings()
    logger.info(f"📋 Model: {settings.GEMINI_MODEL}")
    logger.info(f"📋 Database: {settings.async_database_url}")

    # Create database tables
    await create_tables()

    # Connect tracer to WebSocket for real-time events
    ws_manager = get_ws_manager()
    tracer = get_tracer()
    tracer.add_listener(ws_manager.send_trace_event)

    logger.info("✅ LUMI Backend ready!")
    logger.info("=" * 50)
    logger.info("🌟 LUMI — Your AI Study Bestie is ready!")
    logger.info("=" * 50)

    yield

    # --- SHUTDOWN ---
    logger.info("👋 LUMI Backend shutting down...")


# Create FastAPI app
app = FastAPI(
    title="LUMI — Learning Unified through Multi-agent Intelligence",
    description="Your AI Study Bestie for Learning, Wellness, and Exam Success",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)


# WebSocket endpoint for real-time agent activity
@app.websocket("/ws/activity")
async def websocket_activity(websocket: WebSocket):
    """WebSocket endpoint for real-time agent activity feed."""
    ws_manager = get_ws_manager()
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive, receive any client messages
            data = await websocket.receive_text()
            # Echo back for ping/pong
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(
        "backend.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=True,
    )
