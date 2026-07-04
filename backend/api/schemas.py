"""
LUMI API Schemas
Pydantic models for all API request/response types.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# --- Chat ---
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10000, description="User message to LUMI")
    user_id: str = Field(default="default_user", description="User identifier")
    session_id: Optional[str] = Field(default=None, description="Session ID for continuity")
    file_path: Optional[str] = Field(default=None, description="Path to uploaded file to attach")


class ChatResponse(BaseModel):
    response: str = Field(..., description="LUMI's response")
    agent_used: str = Field(default="lumi_orchestrator", description="Which agent handled the request")
    session_id: str = Field(default="", description="Session ID for continuity")
    traces: List[Dict[str, Any]] = Field(default_factory=list, description="Agent activity traces")


# --- File Upload ---
class UploadResponse(BaseModel):
    status: str
    filename: str = ""
    message: str = ""
    extracted_text: str = ""
    file_path: str = ""


# --- Dashboard ---
class DashboardData(BaseModel):
    student: Dict[str, Any] = {}
    recent_quizzes: List[Dict[str, Any]] = []
    upcoming_exams: List[Dict[str, Any]] = []
    achievements: List[Dict[str, Any]] = []
    wellness: List[Dict[str, Any]] = []
    active_plan: Optional[Dict[str, Any]] = None


# --- Quiz ---
class QuizStartRequest(BaseModel):
    topic: str = Field(..., description="Quiz topic")
    subject: str = Field(default="", description="Subject area")
    difficulty: str = Field(default="medium", description="easy, medium, or hard")
    num_questions: int = Field(default=5, ge=1, le=20, description="Number of questions")
    question_type: str = Field(default="mcq", description="mcq, short_answer, true_false, mixed")


class QuizSubmitRequest(BaseModel):
    quiz_data: str = Field(..., description="Original quiz JSON")
    answers: Dict[str, str] = Field(..., description="Student answers {question_id: answer}")
    user_id: str = Field(default="default_user")
    subject: str = Field(default="")
    topic: str = Field(default="")
    difficulty: str = Field(default="medium")


# --- Study Plan ---
class StudyPlanRequest(BaseModel):
    subjects: str = Field(..., description="Comma-separated subjects")
    exam_dates: str = Field(default="", description="Exam dates")
    daily_hours: float = Field(default=4.0, ge=0.5, le=16)
    plan_type: str = Field(default="weekly")


# --- Wellness ---
class WellnessLogRequest(BaseModel):
    user_id: str = Field(default="default_user")
    sleep_hours: float = Field(default=0, ge=0, le=24)
    study_hours: float = Field(default=0, ge=0, le=24)
    breaks_taken: int = Field(default=0, ge=0)
    water_glasses: int = Field(default=0, ge=0)
    mood: str = Field(default="neutral")


# --- Exam ---
class ExamRequest(BaseModel):
    user_id: str = Field(default="default_user")
    subject: str
    title: str
    exam_date: str
    topics: List[str] = []
    importance: str = Field(default="medium")


# --- Health ---
class HealthResponse(BaseModel):
    status: str = "healthy"
    version: str = "1.0.0"
    agents_loaded: int = 0
    database: str = "connected"
