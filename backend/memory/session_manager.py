"""
LUMI Session Manager
Bridges ADK's InMemorySessionService with SQLite persistence.
Loads student profile into session state on start, persists on end.
"""

import uuid
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timezone

from google.adk.sessions import InMemorySessionService
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.models import Student
from backend.database.connection import get_session_factory

logger = logging.getLogger("lumi.memory.session")

# App name for ADK sessions
LUMI_APP_NAME = "lumi"


class LumiSessionManager:
    """
    Manages ADK sessions with SQLite-backed persistence.
    
    On session creation:
      - Loads student profile from DB into session state
    On session update:
      - Persists updated state back to DB
    """

    def __init__(self):
        self.adk_session_service = InMemorySessionService()
        self._active_sessions: Dict[str, str] = {}  # user_id -> session_id

    async def get_or_create_session(
        self, user_id: str, session_id: Optional[str] = None
    ):
        """
        Get existing session or create a new one with student profile loaded.
        """
        # Resolve the session_id to check (either provided directly, or tracked actively for the user)
        resolved_session_id = session_id or self._active_sessions.get(user_id)

        if resolved_session_id:
            try:
                session = await self.adk_session_service.get_session(
                    app_name=LUMI_APP_NAME,
                    user_id=user_id,
                    session_id=resolved_session_id,
                )
                if session:
                    # Update active sessions tracking
                    self._active_sessions[user_id] = resolved_session_id
                    return session
            except Exception:
                pass  # Session expired or doesn't exist, will create a new one

        # Resolve session ID for a new session
        if resolved_session_id is None:
            resolved_session_id = str(uuid.uuid4())

        # Load student profile from DB
        initial_state = await self._load_student_state(user_id)

        session = await self.adk_session_service.create_session(
            app_name=LUMI_APP_NAME,
            user_id=user_id,
            session_id=resolved_session_id,
            state=initial_state,
        )

        self._active_sessions[user_id] = resolved_session_id
        logger.info(f"📝 Session created: user={user_id}, session={resolved_session_id}")
        return session

    async def _load_student_state(self, user_id: str) -> Dict[str, Any]:
        """Load student profile from SQLite into ADK session state."""
        factory = get_session_factory()
        async with factory() as db:
            result = await db.execute(
                select(Student).where(Student.user_id == user_id)
            )
            student = result.scalar_one_or_none()

        if student:
            state = {
                "user:student_id": student.id,
                "user:display_name": student.display_name,
                "user:learning_style": student.learning_style,
                "user:preferred_summary_style": student.preferred_summary_style,
                "user:difficulty_preference": student.difficulty_preference,
                "user:daily_study_hours": student.daily_study_hours,
                "user:subjects": student.subjects or [],
                "user:weak_topics": student.weak_topics or [],
                "user:strong_topics": student.strong_topics or [],
                "user:grade_level": student.grade_level,
                "user:study_streak": student.study_streak,
                "user:longest_streak": student.longest_streak,
                "user:total_study_minutes": student.total_study_minutes,
                "user:total_quizzes_taken": student.total_quizzes_taken,
                "user:xp_points": student.xp_points,
                "user:consent_data_storage": student.consent_data_storage,
                "user:is_new_user": False,
            }
            logger.info(f"📂 Loaded profile for user: {user_id}")
            return state
        else:
            logger.info(f"🆕 New user, creating default state: {user_id}")
            return {
                "user:display_name": "Student",
                "user:learning_style": "balanced",
                "user:preferred_summary_style": "bullet_points",
                "user:difficulty_preference": "medium",
                "user:daily_study_hours": 4.0,
                "user:subjects": [],
                "user:weak_topics": [],
                "user:strong_topics": [],
                "user:grade_level": "",
                "user:study_streak": 0,
                "user:longest_streak": 0,
                "user:total_study_minutes": 0,
                "user:total_quizzes_taken": 0,
                "user:xp_points": 0,
                "user:consent_data_storage": False,
                "user:is_new_user": True,
            }

    async def persist_session_state(self, user_id: str, state: Dict[str, Any]):
        """Persist session state changes back to SQLite."""
        factory = get_session_factory()
        async with factory() as db:
            result = await db.execute(
                select(Student).where(Student.user_id == user_id)
            )
            student = result.scalar_one_or_none()

            if not student:
                student = Student(user_id=user_id)
                db.add(student)

            # Update from state
            if "user:display_name" in state:
                student.display_name = state["user:display_name"]
            if "user:learning_style" in state:
                student.learning_style = state["user:learning_style"]
            if "user:preferred_summary_style" in state:
                student.preferred_summary_style = state["user:preferred_summary_style"]
            if "user:difficulty_preference" in state:
                student.difficulty_preference = state["user:difficulty_preference"]
            if "user:daily_study_hours" in state:
                student.daily_study_hours = state["user:daily_study_hours"]
            if "user:subjects" in state:
                student.subjects = state["user:subjects"]
            if "user:weak_topics" in state:
                student.weak_topics = state["user:weak_topics"]
            if "user:strong_topics" in state:
                student.strong_topics = state["user:strong_topics"]
            if "user:grade_level" in state:
                student.grade_level = state["user:grade_level"]
            if "user:study_streak" in state:
                student.study_streak = state["user:study_streak"]
            if "user:longest_streak" in state:
                student.longest_streak = max(
                    student.longest_streak or 0,
                    state.get("user:study_streak", 0)
                )
            if "user:total_study_minutes" in state:
                student.total_study_minutes = state["user:total_study_minutes"]
            if "user:total_quizzes_taken" in state:
                student.total_quizzes_taken = state["user:total_quizzes_taken"]
            if "user:xp_points" in state:
                student.xp_points = state["user:xp_points"]
            if "user:consent_data_storage" in state:
                student.consent_data_storage = state["user:consent_data_storage"]
                if state["user:consent_data_storage"] and not student.consent_given_at:
                    student.consent_given_at = datetime.now(timezone.utc)

            student.updated_at = datetime.now(timezone.utc)
            await db.commit()

        logger.info(f"💾 Session state persisted for user: {user_id}")

    async def get_session_service(self) -> InMemorySessionService:
        """Get the underlying ADK session service."""
        return self.adk_session_service


# Singleton instance
_session_manager: Optional[LumiSessionManager] = None


def get_session_manager() -> LumiSessionManager:
    """Get the singleton session manager."""
    global _session_manager
    if _session_manager is None:
        _session_manager = LumiSessionManager()
    return _session_manager
