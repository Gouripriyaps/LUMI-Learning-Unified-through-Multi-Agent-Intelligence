"""
LUMI Agent Tracer
Records agent execution traces for observability.
Emits real-time events and persists to database.
"""

import time
import uuid
import logging
import asyncio
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any, Callable
from dataclasses import dataclass, field, asdict

from backend.database.models import AgentTrace
from backend.database.connection import get_session_factory

logger = logging.getLogger("lumi.observability.tracer")


@dataclass
class TraceEvent:
    """A single trace event."""
    timestamp: str = ""
    request_id: str = ""
    session_id: str = ""
    agent_name: str = ""
    action: str = ""
    status: str = "started"  # started, completed, error
    duration_ms: float = 0.0
    details: Dict[str, Any] = field(default_factory=dict)
    error: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


class AgentTracer:
    """
    Traces agent execution with real-time event emission.
    Supports WebSocket broadcasting for the UI activity feed.
    """

    def __init__(self):
        self._event_listeners: List[Callable] = []
        self._traces: List[TraceEvent] = []
        self._factory = get_session_factory()

    def add_listener(self, callback: Callable):
        """Add a real-time event listener (e.g., WebSocket broadcaster)."""
        self._event_listeners.append(callback)

    def remove_listener(self, callback: Callable):
        """Remove an event listener."""
        if callback in self._event_listeners:
            self._event_listeners.remove(callback)

    async def _emit_event(self, event: TraceEvent):
        """Emit event to all registered listeners."""
        event_dict = event.to_dict()
        self._traces.append(event)

        # Keep only last 100 traces in memory
        if len(self._traces) > 100:
            self._traces = self._traces[-100:]

        for listener in self._event_listeners:
            try:
                if asyncio.iscoroutinefunction(listener):
                    await listener(event_dict)
                else:
                    listener(event_dict)
            except Exception as e:
                logger.error(f"Error emitting trace event: {e}")

    async def trace_agent_start(
        self,
        agent_name: str,
        action: str,
        session_id: str = "",
        request_id: str = "",
        details: Dict[str, Any] = None,
    ) -> str:
        """Record the start of an agent action. Returns a trace_id."""
        trace_id = request_id or str(uuid.uuid4())

        event = TraceEvent(
            timestamp=datetime.now(timezone.utc).isoformat(),
            request_id=trace_id,
            session_id=session_id,
            agent_name=agent_name,
            action=action,
            status="started",
            details=details or {},
        )

        await self._emit_event(event)
        logger.info(f"🔵 [{agent_name}] Started: {action}")

        return trace_id

    async def trace_agent_complete(
        self,
        trace_id: str,
        agent_name: str,
        action: str,
        duration_ms: float,
        session_id: str = "",
        details: Dict[str, Any] = None,
    ):
        """Record successful completion of an agent action."""
        event = TraceEvent(
            timestamp=datetime.now(timezone.utc).isoformat(),
            request_id=trace_id,
            session_id=session_id,
            agent_name=agent_name,
            action=action,
            status="completed",
            duration_ms=duration_ms,
            details=details or {},
        )

        await self._emit_event(event)
        await self._persist_trace(event)
        logger.info(f"🟢 [{agent_name}] Completed: {action} ({duration_ms:.0f}ms)")

    async def trace_agent_error(
        self,
        trace_id: str,
        agent_name: str,
        action: str,
        error: str,
        duration_ms: float = 0,
        session_id: str = "",
    ):
        """Record an agent error."""
        event = TraceEvent(
            timestamp=datetime.now(timezone.utc).isoformat(),
            request_id=trace_id,
            session_id=session_id,
            agent_name=agent_name,
            action=action,
            status="error",
            duration_ms=duration_ms,
            error=error,
        )

        await self._emit_event(event)
        await self._persist_trace(event)
        logger.error(f"🔴 [{agent_name}] Error: {action} - {error}")

    async def trace_tool_call(
        self,
        agent_name: str,
        tool_name: str,
        parameters: Dict[str, Any] = None,
        session_id: str = "",
    ):
        """Record a tool call within an agent."""
        event = TraceEvent(
            timestamp=datetime.now(timezone.utc).isoformat(),
            request_id=str(uuid.uuid4()),
            session_id=session_id,
            agent_name=agent_name,
            action=f"tool_call:{tool_name}",
            status="completed",
            details={"tool": tool_name, "parameters": parameters or {}},
        )

        await self._emit_event(event)
        logger.info(f"🔧 [{agent_name}] Tool: {tool_name}")

    async def trace_memory_update(
        self,
        key: str,
        session_id: str = "",
    ):
        """Record a memory/state update."""
        event = TraceEvent(
            timestamp=datetime.now(timezone.utc).isoformat(),
            session_id=session_id,
            agent_name="memory",
            action="state_update",
            status="completed",
            details={"key": key},
        )

        await self._emit_event(event)
        logger.info(f"💾 Memory updated: {key}")

    def get_recent_traces(self, limit: int = 50) -> List[Dict]:
        """Get recent trace events."""
        return [t.to_dict() for t in self._traces[-limit:]]

    async def _persist_trace(self, event: TraceEvent):
        """Persist trace event to database."""
        try:
            async with self._factory() as db:
                trace = AgentTrace(
                    session_id=event.session_id,
                    request_id=event.request_id,
                    agent_name=event.agent_name,
                    action=event.action,
                    status=event.status,
                    duration_ms=event.duration_ms,
                    input_summary=str(event.details)[:500],
                    error_message=event.error,
                )
                db.add(trace)
                await db.commit()
        except Exception as e:
            logger.error(f"Failed to persist trace: {e}")


class TraceContext:
    """Context manager for tracing agent execution."""

    def __init__(
        self,
        tracer: AgentTracer,
        agent_name: str,
        action: str,
        session_id: str = "",
    ):
        self.tracer = tracer
        self.agent_name = agent_name
        self.action = action
        self.session_id = session_id
        self.trace_id = ""
        self._start_time = 0

    async def __aenter__(self):
        self._start_time = time.time()
        self.trace_id = await self.tracer.trace_agent_start(
            agent_name=self.agent_name,
            action=self.action,
            session_id=self.session_id,
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        duration_ms = (time.time() - self._start_time) * 1000
        if exc_type:
            await self.tracer.trace_agent_error(
                trace_id=self.trace_id,
                agent_name=self.agent_name,
                action=self.action,
                error=str(exc_val),
                duration_ms=duration_ms,
                session_id=self.session_id,
            )
        else:
            await self.tracer.trace_agent_complete(
                trace_id=self.trace_id,
                agent_name=self.agent_name,
                action=self.action,
                duration_ms=duration_ms,
                session_id=self.session_id,
            )
        return False  # Don't suppress exceptions


# Singleton
_tracer: Optional[AgentTracer] = None


def get_tracer() -> AgentTracer:
    """Get the singleton tracer."""
    global _tracer
    if _tracer is None:
        _tracer = AgentTracer()
    return _tracer
