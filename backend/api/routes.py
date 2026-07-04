"""
LUMI API Routes
FastAPI endpoints for the LUMI backend.
"""

import os
import uuid
import time
import logging
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from google.adk.runners import Runner
from google.genai import types as genai_types

from backend.config import get_settings
from backend.api.schemas import (
    ChatRequest, ChatResponse, UploadResponse, DashboardData,
    QuizStartRequest, QuizSubmitRequest, WellnessLogRequest, ExamRequest, HealthResponse,
)
from backend.agents.orchestrator import get_orchestrator
from backend.memory.session_manager import get_session_manager, LUMI_APP_NAME
from backend.memory.student_profile import get_profile_manager
from sqlalchemy import select
from backend.database.connection import get_session_factory
from backend.database.models import Student, ChatMessage
from backend.security.file_validator import validate_uploaded_file, MIME_TYPES
from backend.observability.tracer import get_tracer, TraceContext
from backend.observability.audit import get_audit_logger

logger = logging.getLogger("lumi.api.routes")
router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        agents_loaded=10,
        database="connected",
    )


@router.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Send a message to LUMI and get a response.
    The orchestrator delegates to the appropriate sub-agent.
    """
    tracer = get_tracer()
    settings = get_settings()

    async with TraceContext(tracer, "lumi_orchestrator", "chat_request", request.session_id or ""):
        max_retries = 3
        base_delay = 2.0
        
        for attempt in range(max_retries):
            try:
                import asyncio
                # Get or create session
                session_manager = get_session_manager()
                session = await session_manager.get_or_create_session(
                    user_id=request.user_id,
                    session_id=request.session_id,
                )

                # Create runner
                orchestrator = get_orchestrator()
                runner = Runner(
                    agent=orchestrator,
                    app_name=LUMI_APP_NAME,
                    session_service=session_manager.adk_session_service,
                )

                # Build user message parts
                parts = [genai_types.Part(text=request.message)]

                # Support multimodal inputs
                if request.file_path:
                    file_path = Path(request.file_path)
                    if file_path.exists():
                        suffix = file_path.suffix.lower().lstrip(".")
                        mime = MIME_TYPES.get(suffix) or "application/octet-stream"
                        try:
                            with open(file_path, "rb") as f:
                                file_bytes = f.read()
                            
                            parts.append(genai_types.Part(
                                inline_data=genai_types.Blob(
                                    data=file_bytes,
                                    mime_type=mime,
                                )
                            ))
                            logger.info(f"Attached multimodal part: {file_path.name} ({mime})")
                        except Exception as fe:
                            logger.error(f"Failed to read attached file {file_path}: {fe}")

                user_content = genai_types.Content(
                    role="user",
                    parts=parts,
                )

                # Run the agent
                response_text = ""
                agent_used = "lumi_orchestrator"

                async for event in runner.run_async(
                    user_id=request.user_id,
                    session_id=session.id,
                    new_message=user_content,
                ):
                    if event.content and event.content.parts:
                        for part in event.content.parts:
                            if part.text:
                                response_text += part.text
                    if hasattr(event, 'agent_name') and event.agent_name:
                        agent_used = event.agent_name

                    # Trace agent activity
                    if hasattr(event, 'agent_name') and event.agent_name:
                        await tracer.trace_tool_call(
                            agent_name=event.agent_name,
                            tool_name="response_generation",
                            session_id=session.id,
                        )

                # Save messages to database persistent history
                try:
                    db_factory = get_session_factory()
                    async with db_factory() as db:
                        # Save user message
                        user_msg = ChatMessage(
                            user_id=request.user_id,
                            session_id=session.id,
                            role="user",
                            content=request.message,
                            agent="user",
                        )
                        # Save assistant response
                        assistant_msg = ChatMessage(
                            user_id=request.user_id,
                            session_id=session.id,
                            role="assistant",
                            content=response_text or "I'm thinking... Could you rephrase that?",
                            agent=agent_used,
                        )
                        db.add(user_msg)
                        db.add(assistant_msg)
                        await db.commit()
                except Exception as dbe:
                    logger.error(f"Failed to persist chat messages to database: {dbe}")

                # Persist session state
                if session.state:
                    await session_manager.persist_session_state(
                        request.user_id, dict(session.state)
                    )

                return ChatResponse(
                    response=response_text or "I'm thinking... Could you rephrase that?",
                    agent_used=agent_used,
                    session_id=session.id,
                    traces=tracer.get_recent_traces(10),
                )

            except Exception as e:
                error_str = str(e)
                if ("503" in error_str or "429" in error_str or "UNAVAILABLE" in error_str) and attempt < max_retries - 1:
                    logger.warning(f"Model API error (503/429), retrying attempt {attempt + 1}/{max_retries} in {base_delay}s... Error: {error_str[:100]}")
                    import asyncio
                    await asyncio.sleep(base_delay)
                    base_delay *= 2  # Exponential backoff
                    continue
                else:
                    logger.error(f"Chat error: {e}", exc_info=True)
                    await tracer.trace_agent_error(
                        trace_id="", agent_name="lumi_orchestrator",
                        action="chat_request", error=str(e),
                    )
                    return ChatResponse(
                        response=f"Sorry, I encountered an issue processing your message. Please try again! 🙏\n\nError details: {str(e)[:200]}",
                        agent_used="lumi_orchestrator",
                        session_id=request.session_id or "",
                    )


@router.post("/api/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...), user_id: str = "default_user"):
    """Upload a file (PDF, image, text) for analysis."""
    settings = get_settings()
    audit = get_audit_logger()

    # Read file content
    content = await file.read()

    # Validate
    is_valid, safe_name, error = validate_uploaded_file(
        filename=file.filename or "unknown",
        file_content=content,
        allowed_extensions=settings.allowed_extensions,
        max_size_bytes=settings.max_file_size_bytes,
    )

    if not is_valid:
        await audit.log_file_rejected(user_id, file.filename or "unknown", error)
        raise HTTPException(status_code=400, detail=error)

    # Save file
    upload_dir = settings.UPLOAD_DIR
    file_path = upload_dir / safe_name

    # Avoid overwriting
    if file_path.exists():
        stem = file_path.stem
        suffix = file_path.suffix
        file_path = upload_dir / f"{stem}_{uuid.uuid4().hex[:6]}{suffix}"

    with open(file_path, "wb") as f:
        f.write(content)

    # Extract text for PDFs
    extracted_text = ""
    if safe_name.lower().endswith(".pdf"):
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(str(file_path))
            for page in reader.pages:
                text = page.extract_text() or ""
                extracted_text += text + "\n"
            extracted_text = extracted_text[:5000]  # Limit
        except Exception as e:
            logger.warning(f"PDF extraction failed: {e}")

    elif safe_name.lower().endswith((".txt", ".md")):
        extracted_text = content.decode("utf-8", errors="replace")[:5000]

    logger.info(f"📁 File uploaded: {safe_name} by {user_id}")

    return UploadResponse(
        status="success",
        filename=safe_name,
        message=f"File '{safe_name}' uploaded successfully!",
        extracted_text=extracted_text,
        file_path=str(file_path),
    )


@router.get("/api/dashboard", response_model=DashboardData)
async def get_dashboard(user_id: str = "default_user", display_name: Optional[str] = None):
    """Get dashboard data for the student."""
    profile_manager = get_profile_manager()
    if display_name:
        async with profile_manager._factory() as db:
            student = await profile_manager._get_student(db, user_id)
            if not student:
                student = Student(user_id=user_id, display_name=display_name)
                db.add(student)
                await db.commit()
            elif student.display_name != display_name:
                student.display_name = display_name
                await db.commit()
    data = await profile_manager.get_dashboard_data(user_id)
    return DashboardData(**data)


@router.post("/api/wellness")
async def log_wellness(request: WellnessLogRequest):
    """Log wellness data."""
    profile_manager = get_profile_manager()
    log = await profile_manager.log_wellness(
        user_id=request.user_id,
        sleep_hours=request.sleep_hours,
        study_hours=request.study_hours,
        breaks_taken=request.breaks_taken,
        water_glasses=request.water_glasses,
        mood=request.mood,
    )
    return {"status": "success", "message": "Wellness data logged!"}


@router.post("/api/exam")
async def add_exam(request: ExamRequest):
    """Add an upcoming exam."""
    profile_manager = get_profile_manager()
    exam = await profile_manager.save_exam(
        user_id=request.user_id,
        subject=request.subject,
        title=request.title,
        exam_date=request.exam_date,
        topics=request.topics,
        importance=request.importance,
    )
    return {"status": "success", "message": f"Exam '{request.title}' added!"}


@router.get("/api/traces")
async def get_traces(limit: int = 50):
    """Get recent agent activity traces."""
    tracer = get_tracer()
    return {"traces": tracer.get_recent_traces(limit)}


@router.get("/api/audit")
async def get_audit_logs(user_id: Optional[str] = None, limit: int = 50):
    """Get security audit logs."""
    audit = get_audit_logger()
    logs = await audit.get_audit_logs(user_id=user_id, limit=limit)
    return {"logs": logs}


@router.get("/api/history")
async def get_chat_history(user_id: str = "default_user", limit: int = 50):
    """Retrieve chat history for a student."""
    try:
        db_factory = get_session_factory()
        async with db_factory() as db:
            result = await db.execute(
                select(ChatMessage)
                .where(ChatMessage.user_id == user_id)
                .order_by(ChatMessage.created_at.asc())
                .limit(limit)
            )
            messages = result.scalars().all()
            
            # Format to match st.session_state.chat_history format
            formatted = []
            for msg in messages:
                formatted.append({
                    "role": msg.role,
                    "content": msg.content,
                    "agent": msg.agent,
                })
            return {"messages": formatted}
    except Exception as e:
        logger.error(f"Failed to retrieve chat history: {e}")
        return {"messages": []}



@router.post("/api/quiz/submit")
async def submit_quiz(request: QuizSubmitRequest):
    """Submit quiz answers and save the result to the database."""
    import json
    try:
        quiz_data = json.loads(request.quiz_data) if isinstance(request.quiz_data, str) else request.quiz_data
        questions = quiz_data.get("questions", [])

        # Calculate score from submitted answers
        correct_count = 0
        for q in questions:
            q_id = str(q.get("id"))
            correct_letter = str(q.get("correct_answer", "")).strip().upper()
            selected = request.answers.get(q_id, "")
            # Extract letter from option like "A) Option text"
            selected_letter = ""
            if selected:
                if ")" in selected:
                    selected_letter = selected.split(")")[0].strip().upper()
                else:
                    selected_letter = selected.strip().upper()
            if selected_letter == correct_letter:
                correct_count += 1

        total_questions = len(questions)
        profile_manager = get_profile_manager()
        result = await profile_manager.save_quiz_result(
            user_id=request.user_id,
            subject=request.subject or quiz_data.get("subject", "General"),
            topic=request.topic or quiz_data.get("topic", "General"),
            difficulty=request.difficulty or quiz_data.get("difficulty", "medium"),
            total_questions=total_questions,
            correct_answers=correct_count,
            questions_data=questions,
        )

        score_pct = (correct_count / total_questions * 100) if total_questions > 0 else 0
        return {
            "status": "success",
            "correct": correct_count,
            "total": total_questions,
            "score_percentage": round(score_pct, 1),
            "message": f"Quiz saved! You scored {correct_count}/{total_questions} ({score_pct:.0f}%)",
        }
    except Exception as e:
        logger.error(f"Quiz submit error: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}
