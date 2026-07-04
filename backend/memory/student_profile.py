"""
LUMI Student Profile Manager
Manages student learning preferences and history in the database.
"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.models import (
    Student, QuizResult, StudySession, Achievement,
    WellnessLog, Exam, StudyPlan, Note
)
from backend.database.connection import get_session_factory

logger = logging.getLogger("lumi.memory.profile")


class StudentProfileManager:
    """Manages student profile data and analytics."""

    def __init__(self):
        self._factory = get_session_factory()

    async def get_or_create_student(self, user_id: str) -> Student:
        """Get existing student or create a new profile."""
        async with self._factory() as db:
            result = await db.execute(
                select(Student).where(Student.user_id == user_id)
            )
            student = result.scalar_one_or_none()

            if not student:
                student = Student(user_id=user_id)
                db.add(student)
                await db.commit()
                await db.refresh(student)
                logger.info(f"🆕 Created new student profile: {user_id}")

            return student

    async def save_quiz_result(
        self,
        user_id: str,
        subject: str,
        topic: str,
        difficulty: str,
        total_questions: int,
        correct_answers: int,
        questions_data: list,
        time_taken_seconds: int = 0,
    ) -> QuizResult:
        """Save a quiz result and update student stats."""
        async with self._factory() as db:
            student = await self._get_student(db, user_id)
            if not student:
                return None

            score_pct = (correct_answers / total_questions * 100) if total_questions > 0 else 0

            quiz = QuizResult(
                student_id=student.id,
                subject=subject,
                topic=topic,
                difficulty=difficulty,
                total_questions=total_questions,
                correct_answers=correct_answers,
                score_percentage=score_pct,
                time_taken_seconds=time_taken_seconds,
                questions_data=questions_data,
            )
            db.add(quiz)

            # Update student stats
            student.total_quizzes_taken = (student.total_quizzes_taken or 0) + 1
            student.xp_points = (student.xp_points or 0) + int(score_pct / 10) * 5

            # Update weak/strong topics based on score
            weak = list(student.weak_topics or [])
            strong = list(student.strong_topics or [])

            if score_pct < 50 and topic not in weak:
                weak.append(topic)
                if topic in strong:
                    strong.remove(topic)
            elif score_pct >= 80 and topic not in strong:
                strong.append(topic)
                if topic in weak:
                    weak.remove(topic)

            student.weak_topics = weak
            student.strong_topics = strong

            await db.commit()
            await db.refresh(quiz)

            # Check for achievements
            await self._check_quiz_achievements(db, student)

            logger.info(f"📝 Quiz saved: {subject}/{topic} = {score_pct:.0f}%")
            return quiz

    async def log_study_session(
        self,
        user_id: str,
        subject: str,
        topic: str = "",
        duration_minutes: int = 0,
        session_type: str = "study",
    ) -> StudySession:
        """Log a study session."""
        async with self._factory() as db:
            student = await self._get_student(db, user_id)
            if not student:
                return None

            session = StudySession(
                student_id=student.id,
                subject=subject,
                topic=topic,
                duration_minutes=duration_minutes,
                session_type=session_type,
            )
            db.add(session)

            # Update total study minutes
            student.total_study_minutes = (student.total_study_minutes or 0) + duration_minutes
            student.xp_points = (student.xp_points or 0) + duration_minutes

            # Update study streak
            await self._update_study_streak(db, student)

            await db.commit()
            return session

    async def save_note(
        self,
        user_id: str,
        title: str,
        content: str,
        note_type: str = "summary",
        subject: str = "",
        topic: str = "",
        cards_data: list = None,
    ) -> Note:
        """Save a note/summary/flashcard set."""
        async with self._factory() as db:
            student = await self._get_student(db, user_id)
            if not student:
                return None

            note = Note(
                student_id=student.id,
                title=title,
                note_type=note_type,
                subject=subject,
                topic=topic,
                content=content,
                cards_data=cards_data or [],
            )
            db.add(note)
            student.total_notes_created = (student.total_notes_created or 0) + 1
            await db.commit()
            await db.refresh(note)
            return note

    async def save_exam(
        self,
        user_id: str,
        subject: str,
        title: str,
        exam_date: str,
        topics: list = None,
        importance: str = "medium",
    ) -> Exam:
        """Save an upcoming exam."""
        async with self._factory() as db:
            student = await self._get_student(db, user_id)
            if not student:
                return None

            exam = Exam(
                student_id=student.id,
                subject=subject,
                title=title,
                exam_date=exam_date,
                topics=topics or [],
                importance=importance,
            )
            db.add(exam)
            await db.commit()
            await db.refresh(exam)
            return exam

    async def log_wellness(
        self,
        user_id: str,
        sleep_hours: float = 0,
        study_hours: float = 0,
        breaks_taken: int = 0,
        water_glasses: int = 0,
        mood: str = "neutral",
    ) -> WellnessLog:
        """Log wellness data for today."""
        async with self._factory() as db:
            student = await self._get_student(db, user_id)
            if not student:
                return None

            today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            wellness = WellnessLog(
                student_id=student.id,
                log_date=today,
                sleep_hours=sleep_hours,
                study_hours=study_hours,
                breaks_taken=breaks_taken,
                water_glasses=water_glasses,
                mood=mood,
            )
            db.add(wellness)
            await db.commit()
            return wellness

    async def get_dashboard_data(self, user_id: str) -> Dict[str, Any]:
        """Get all dashboard data for a student."""
        async with self._factory() as db:
            student = await self._get_student(db, user_id)
            if not student:
                return self._empty_dashboard()

            # Recent quizzes
            quizzes = await db.execute(
                select(QuizResult)
                .where(QuizResult.student_id == student.id)
                .order_by(desc(QuizResult.taken_at))
                .limit(10)
            )
            recent_quizzes = quizzes.scalars().all()

            # Upcoming exams
            today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            exams = await db.execute(
                select(Exam)
                .where(Exam.student_id == student.id, Exam.exam_date >= today)
                .order_by(Exam.exam_date)
                .limit(5)
            )
            upcoming_exams = exams.scalars().all()

            # Achievements
            achievements = await db.execute(
                select(Achievement)
                .where(Achievement.student_id == student.id)
                .order_by(desc(Achievement.earned_at))
                .limit(10)
            )
            recent_achievements = achievements.scalars().all()

            # Wellness (last 7 days)
            week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")
            wellness = await db.execute(
                select(WellnessLog)
                .where(
                    WellnessLog.student_id == student.id,
                    WellnessLog.log_date >= week_ago,
                )
                .order_by(desc(WellnessLog.log_date))
            )
            wellness_data = wellness.scalars().all()

            # Active study plan
            plans = await db.execute(
                select(StudyPlan)
                .where(StudyPlan.student_id == student.id, StudyPlan.is_active == True)
                .limit(1)
            )
            active_plan = plans.scalar_one_or_none()

            return {
                "student": {
                    "display_name": student.display_name,
                    "study_streak": student.study_streak,
                    "longest_streak": student.longest_streak,
                    "xp_points": student.xp_points,
                    "total_quizzes": student.total_quizzes_taken,
                    "total_study_minutes": student.total_study_minutes,
                    "learning_style": student.learning_style,
                    "subjects": student.subjects or [],
                    "weak_topics": student.weak_topics or [],
                    "strong_topics": student.strong_topics or [],
                },
                "recent_quizzes": [
                    {
                        "subject": q.subject,
                        "topic": q.topic,
                        "score": q.score_percentage,
                        "difficulty": q.difficulty,
                        "date": q.taken_at.isoformat() if q.taken_at else "",
                    }
                    for q in recent_quizzes
                ],
                "upcoming_exams": [
                    {
                        "subject": e.subject,
                        "title": e.title,
                        "date": e.exam_date,
                        "topics": e.topics or [],
                        "importance": e.importance,
                    }
                    for e in upcoming_exams
                ],
                "achievements": [
                    {
                        "icon": a.icon,
                        "title": a.title,
                        "description": a.description,
                        "date": a.earned_at.isoformat() if a.earned_at else "",
                    }
                    for a in recent_achievements
                ],
                "wellness": [
                    {
                        "date": w.log_date,
                        "sleep": w.sleep_hours,
                        "study": w.study_hours,
                        "breaks": w.breaks_taken,
                        "water": w.water_glasses,
                        "mood": w.mood,
                    }
                    for w in wellness_data
                ],
                "active_plan": {
                    "title": active_plan.title,
                    "schedule": active_plan.schedule,
                    "daily_tasks": active_plan.daily_tasks,
                } if active_plan else None,
            }

    async def _get_student(self, db: AsyncSession, user_id: str) -> Optional[Student]:
        """Get student by user_id."""
        result = await db.execute(
            select(Student).where(Student.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def _update_study_streak(self, db: AsyncSession, student: Student):
        """Update study streak based on consecutive days."""
        today = datetime.now(timezone.utc).date()
        yesterday = today - timedelta(days=1)

        # Check if studied yesterday
        result = await db.execute(
            select(StudySession)
            .where(
                StudySession.student_id == student.id,
                func.date(StudySession.started_at) == yesterday,
            )
            .limit(1)
        )
        studied_yesterday = result.scalar_one_or_none()

        # Check if already studied today
        result = await db.execute(
            select(StudySession)
            .where(
                StudySession.student_id == student.id,
                func.date(StudySession.started_at) == today,
            )
            .limit(1)
        )
        studied_today = result.scalar_one_or_none()

        if studied_yesterday or (student.study_streak > 0 and studied_today):
            student.study_streak = (student.study_streak or 0) + (0 if studied_today else 1)
        elif not studied_today:
            student.study_streak = 1  # Starting new streak

        student.longest_streak = max(
            student.longest_streak or 0,
            student.study_streak or 0
        )

    async def _check_quiz_achievements(self, db: AsyncSession, student: Student):
        """Check and award quiz-related achievements."""
        milestones = [
            (1, "🎯", "First Quiz!", "Completed your first quiz"),
            (5, "📝", "Quiz Explorer", "Completed 5 quizzes"),
            (10, "🏆", "Quiz Champion", "Completed 10 quizzes"),
            (25, "⭐", "Quiz Master", "Completed 25 quizzes"),
        ]

        for count, icon, title, desc in milestones:
            if student.total_quizzes_taken == count:
                existing = await db.execute(
                    select(Achievement).where(
                        Achievement.student_id == student.id,
                        Achievement.title == title,
                    )
                )
                if not existing.scalar_one_or_none():
                    achievement = Achievement(
                        student_id=student.id,
                        badge_type="quiz",
                        title=title,
                        description=desc,
                        icon=icon,
                    )
                    db.add(achievement)
                    logger.info(f"🏆 Achievement unlocked: {title}")

    def _empty_dashboard(self) -> Dict[str, Any]:
        """Return empty dashboard data for new users."""
        return {
            "student": {
                "display_name": "Student",
                "study_streak": 0,
                "longest_streak": 0,
                "xp_points": 0,
                "total_quizzes": 0,
                "total_study_minutes": 0,
                "learning_style": "balanced",
                "subjects": [],
                "weak_topics": [],
                "strong_topics": [],
            },
            "recent_quizzes": [],
            "upcoming_exams": [],
            "achievements": [],
            "wellness": [],
            "active_plan": None,
        }


# Singleton
_profile_manager: Optional[StudentProfileManager] = None


def get_profile_manager() -> StudentProfileManager:
    """Get the singleton profile manager."""
    global _profile_manager
    if _profile_manager is None:
        _profile_manager = StudentProfileManager()
    return _profile_manager
