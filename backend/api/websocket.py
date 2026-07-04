"""
LUMI WebSocket Manager
Real-time agent activity broadcasting.
"""

import json
import logging
import asyncio
from typing import List, Dict, Any
from fastapi import WebSocket

logger = logging.getLogger("lumi.api.websocket")


class WebSocketManager:
    """Manages WebSocket connections for real-time agent activity feed."""

    def __init__(self):
        self._active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Accept a new WebSocket connection."""
        await websocket.accept()
        self._active_connections.append(websocket)
        logger.info(f"📡 WebSocket connected (total: {len(self._active_connections)})")

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        if websocket in self._active_connections:
            self._active_connections.remove(websocket)
        logger.info(f"📡 WebSocket disconnected (total: {len(self._active_connections)})")

    async def broadcast(self, event: Dict[str, Any]):
        """Broadcast an event to all connected clients."""
        if not self._active_connections:
            return

        message = json.dumps(event)
        disconnected = []

        for connection in self._active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                disconnected.append(connection)

        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)

    async def send_agent_activity(self, agent_name: str, action: str, status: str = "active"):
        """Send an agent activity event."""
        await self.broadcast({
            "type": "agent_activity",
            "agent": agent_name,
            "action": action,
            "status": status,
        })

    async def send_trace_event(self, trace: Dict[str, Any]):
        """Send a trace event from the observability system."""
        await self.broadcast({
            "type": "trace",
            **trace,
        })


# Singleton
_ws_manager = None


def get_ws_manager() -> WebSocketManager:
    """Get the singleton WebSocket manager."""
    global _ws_manager
    if _ws_manager is None:
        _ws_manager = WebSocketManager()
    return _ws_manager
