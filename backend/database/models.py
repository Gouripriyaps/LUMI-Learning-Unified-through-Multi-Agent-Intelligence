"""
LUMI Database Models
SQLAlchemy ORM models for all persistent data.
"""

from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime,
    JSON, ForeignKey, Index
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    """Base class for all database models."""
    pass


class Student(Base):
    """Student profile and learning preferences."""
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(100), unique=True, nullable=False, index=True)
    display_name = Column(String(100), default="Student")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    # Learning preferences
    learning_style = Column(String(50), default="balanced")  # visual, reading, practice, balanced
    preferred_summary_style = Column(String(50), default="bullet_points")
    difficulty_preference = Column(String(20), default="medium")
    daily_study_hours = Column(Float, default=4.0)

    # Academic info
    subjects = Column(JSON, default=list)  # ["math", "physics", "chemistry"]
    weak_topics = Column(JSON, default=list)
    strong_topics = Column(JSON, default=list)
    grade_level = Column(String(20), default="")

    # Gamification
    study_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    total_study_minutes = Column(Integer, default=0)
    total_quizzes_taken = Column(Integer, default=0)
    total_notes_created = Column(Integer, default=0)
    xp_points = Column(Integer, default=0)

    # Consent
    consent_data_storage = Column(Boolean, default=False)
    consent_given_at = Column(DateTime, nullable=True)

    # Relationships
    quiz_results = relationship("QuizResult", back_populates="student", cascade="all, delete-orphan")
    study_sessions = relationship("StudySession", back_populates="student", cascade="all, delete-orphan")
    study_plans = relationship("StudyPlan", back_populates="student", cascade="all, delete-orphan")
    exams = relationship("Exam", back_populates="student", cascade="all, delete-orphan")
    achievements = relationship("Achievement", back_populates="student", cascade="all, delete-orphan")
    wellness_logs = relationship("WellnessLog", back_populates="student", cascade="all, delete-orphan")
    notes = relationship("Note", back_populates="student", cascade="all, delete-orphan")


class StudySession(Base):
    """Record of study activity."""
    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    subject = Column(String(100), nullable=False)
    topic = Column(String(200), default="")
    duration_minutes = Column(Integer, default=0)
    session_type = Column(String(50), default="study")  # study, quiz, review, practice
    started_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    ended_at = Column(DateTime, nullable=True)
    notes = Column(Text, default="")

    student = relationship("Student", back_populates="study_sessions")

    __table_args__ = (
        Index("idx_study_sessions_student_date", "student_id", "started_at"),
    )


class QuizResult(Base):
    """Quiz attempt results."""
    __tablename__ = "quiz_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    subject = Column(String(100), nullable=False)
    topic = Column(String(200), nullable=False)
    difficulty = Column(String(20), default="medium")  # easy, medium, hard
    total_questions = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    score_percentage = Column(Float, default=0.0)
    time_taken_seconds = Column(Integer, default=0)
    questions_data = Column(JSON, default=list)  # Full quiz data
    taken_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="quiz_results")

    __table_args__ = (
        Index("idx_quiz_results_student_subject", "student_id", "subject"),
    )


class StudyPlan(Base):
    """Generated study plans and schedules."""
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    title = Column(String(200), nullable=False)
    plan_type = Column(String(50), default="weekly")  # daily, weekly, revision, exam_prep
    subjects = Column(JSON, default=list)
    schedule = Column(JSON, default=dict)  # Structured schedule data
    daily_tasks = Column(JSON, default=dict)
    start_date = Column(String(20), default="")
    end_date = Column(String(20), default="")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="study_plans")


class Exam(Base):
    """Upcoming exams."""
    __tablename__ = "exams"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    subject = Column(String(100), nullable=False)
    title = Column(String(200), nullable=False)
    exam_date = Column(String(20), nullable=False)
    topics = Column(JSON, default=list)
    importance = Column(String(20), default="medium")  # low, medium, high, critical
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="exams")

    __table_args__ = (
        Index("idx_exams_student_date", "student_id", "exam_date"),
    )


class Achievement(Base):
    """Gamification badges and milestones."""
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    badge_type = Column(String(50), nullable=False)  # streak, quiz, module, goal
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    icon = Column(String(10), default="⭐")
    earned_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="achievements")


class WellnessLog(Base):
    """Wellness tracking data."""
    __tablename__ = "wellness_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    log_date = Column(String(20), nullable=False)
    sleep_hours = Column(Float, default=0.0)
    study_hours = Column(Float, default=0.0)
    breaks_taken = Column(Integer, default=0)
    water_glasses = Column(Integer, default=0)
    mood = Column(String(20), default="neutral")  # great, good, neutral, tired, stressed
    notes = Column(Text, default="")
    logged_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="wellness_logs")

    __table_args__ = (
        Index("idx_wellness_student_date", "student_id", "log_date"),
    )


class Note(Base):
    """Saved notes, summaries, and flashcards."""
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    title = Column(String(200), nullable=False)
    note_type = Column(String(50), default="summary")  # summary, flashcard, formula_sheet, revision_note
    subject = Column(String(100), default="")
    topic = Column(String(200), default="")
    content = Column(Text, default="")
    cards_data = Column(JSON, default=list)  # For flashcards: [{front, back}, ...]
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="notes")


class AuditLog(Base):
    """Security audit trail."""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    user_id = Column(String(100), default="")
    session_id = Column(String(100), default="")
    event_type = Column(String(50), nullable=False)  # pii_detected, input_blocked, consent_change, file_rejected
    agent_name = Column(String(100), default="")
    details = Column(JSON, default=dict)
    severity = Column(String(20), default="info")  # info, warning, critical


class AgentTrace(Base):
    """Agent execution traces for observability."""
    __tablename__ = "agent_traces"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    session_id = Column(String(100), default="")
    request_id = Column(String(100), default="")
    agent_name = Column(String(100), nullable=False)
    action = Column(String(100), default="")
    status = Column(String(20), default="started")  # started, completed, error
    duration_ms = Column(Float, default=0.0)
    input_summary = Column(Text, default="")
    output_summary = Column(Text, default="")
    tool_calls = Column(JSON, default=list)
    error_message = Column(Text, default="")


class ConsentRecord(Base):
    """PII consent management records."""
    __tablename__ = "consent_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(100), nullable=False)
    data_category = Column(String(50), nullable=False)  # personal_info, study_data, wellness_data
    consent_given = Column(Boolean, default=False)
    given_at = Column(DateTime, nullable=True)
    revoked_at = Column(DateTime, nullable=True)
    ip_address = Column(String(50), default="")


class ChatMessage(Base):
    """Persisted chat messages for session history."""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(100), nullable=False, index=True)
    session_id = Column(String(100), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    agent = Column(String(100), default="lumi_orchestrator")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

