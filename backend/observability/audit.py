"""
LUMI Audit Logger
Security audit trail for compliance and monitoring.
"""

import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from backend.database.models import AuditLog
from backend.database.connection import get_session_factory

logger = logging.getLogger("lumi.observability.audit")


class AuditLogger:
    """Records security-related events for audit compliance."""

    def __init__(self):
        self._factory = get_session_factory()

    async def log_event(
        self,
        event_type: str,
        user_id: str = "",
        session_id: str = "",
        agent_name: str = "",
        details: Dict[str, Any] = None,
        severity: str = "info",
    ):
        """Log a security audit event."""
        try:
            async with self._factory() as db:
                entry = AuditLog(
                    user_id=user_id,
                    session_id=session_id,
                    event_type=event_type,
                    agent_name=agent_name,
                    details=details or {},
                    severity=severity,
                )
                db.add(entry)
                await db.commit()

            logger.info(
                f"📋 Audit [{severity.upper()}]: {event_type} "
                f"(user={user_id}, agent={agent_name})"
            )
        except Exception as e:
            logger.error(f"Failed to write audit log: {e}")

    async def log_pii_detection(
        self,
        user_id: str,
        session_id: str,
        pii_types: list,
        count: int,
    ):
        """Log PII detection event."""
        await self.log_event(
            event_type="pii_detected",
            user_id=user_id,
            session_id=session_id,
            details={"pii_types": pii_types, "count": count},
            severity="warning",
        )

    async def log_input_blocked(
        self,
        user_id: str,
        session_id: str,
        reason: str,
    ):
        """Log blocked input event."""
        await self.log_event(
            event_type="input_blocked",
            user_id=user_id,
            session_id=session_id,
            details={"reason": reason},
            severity="warning",
        )

    async def log_file_rejected(
        self,
        user_id: str,
        filename: str,
        reason: str,
    ):
        """Log rejected file upload."""
        await self.log_event(
            event_type="file_rejected",
            user_id=user_id,
            details={"filename": filename, "reason": reason},
            severity="warning",
        )

    async def log_consent_change(
        self,
        user_id: str,
        data_category: str,
        consent_given: bool,
    ):
        """Log consent status change."""
        await self.log_event(
            event_type="consent_change",
            user_id=user_id,
            details={
                "category": data_category,
                "action": "granted" if consent_given else "revoked",
            },
            severity="info",
        )

    async def get_audit_logs(
        self,
        user_id: Optional[str] = None,
        limit: int = 100,
    ) -> list:
        """Retrieve audit logs, optionally filtered by user."""
        from sqlalchemy import select, desc
        async with self._factory() as db:
            query = select(AuditLog).order_by(desc(AuditLog.timestamp)).limit(limit)
            if user_id:
                query = query.where(AuditLog.user_id == user_id)
            result = await db.execute(query)
            logs = result.scalars().all()
            return [
                {
                    "timestamp": log.timestamp.isoformat() if log.timestamp else "",
                    "event_type": log.event_type,
                    "user_id": log.user_id,
                    "agent_name": log.agent_name,
                    "details": log.details,
                    "severity": log.severity,
                }
                for log in logs
            ]


# Singleton
_audit_logger: Optional[AuditLogger] = None


def get_audit_logger() -> AuditLogger:
    """Get the singleton audit logger."""
    global _audit_logger
    if _audit_logger is None:
        _audit_logger = AuditLogger()
    return _audit_logger
