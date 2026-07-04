"""
LUMI Skill: Progress Analysis
Computes study analytics, streaks, and identifies weak areas.
Used by Progress Tracking Agent and Orchestrator.
"""

import logging

logger = logging.getLogger("lumi.skills.progress")


def analyze_progress(
    quiz_history: str = "",
    study_sessions: str = "",
    subjects: str = "",
    goals: str = "",
) -> str:
    """
    Analyze a student's learning progress and generate insights.

    Args:
        quiz_history: JSON string of recent quiz results
        study_sessions: JSON string of recent study sessions
        subjects: Comma-separated list of subjects being studied
        goals: Student's study goals

    Returns:
        A prompt for the LLM to analyze progress.
    """
    prompt = f"""Analyze this student's learning progress and provide actionable insights:

📚 **Subjects**: {subjects or 'Not specified'}
🎯 **Goals**: {goals or 'Not specified'}

**Quiz History:**
{quiz_history or 'No quiz data yet'}

**Study Sessions:**
{study_sessions or 'No study session data yet'}

**Provide analysis in this format:**
{{
    "overall_progress": {{
        "score": "0-100 overall progress score",
        "trend": "improving/stable/declining",
        "summary": "Brief overall assessment"
    }},
    "subject_breakdown": [
        {{
            "subject": "Mathematics",
            "progress_percentage": 75,
            "average_quiz_score": 82,
            "total_study_hours": 12,
            "trend": "improving",
            "status": "on_track"
        }}
    ],
    "strengths": [
        "Topic/area where student excels"
    ],
    "weak_areas": [
        {{
            "topic": "Calculus",
            "reason": "Low quiz scores (avg 45%)",
            "recommendation": "Review fundamentals and practice more problems"
        }}
    ],
    "study_habits": {{
        "consistency": "regular/irregular",
        "average_daily_hours": 3.5,
        "peak_study_day": "Tuesday",
        "recommendation": "Study habit improvement suggestion"
    }},
    "next_steps": [
        "Specific actionable recommendation 1",
        "Specific actionable recommendation 2",
        "Specific actionable recommendation 3"
    ],
    "encouragement": "Personalized motivational message based on actual progress"
}}

Be specific and data-driven. Base recommendations on actual quiz scores and study patterns.
Avoid generic advice — make it personal to this student's data."""

    return prompt


def calculate_study_streak_info(
    study_streak: int = 0,
    longest_streak: int = 0,
    total_study_minutes: int = 0,
    total_quizzes: int = 0,
    xp_points: int = 0,
) -> str:
    """
    Generate streak and gamification information.

    Args:
        study_streak: Current consecutive study days
        longest_streak: Longest ever streak
        total_study_minutes: Total minutes studied
        total_quizzes: Total quizzes taken
        xp_points: Experience points earned

    Returns:
        Formatted streak and achievement information.
    """
    total_hours = total_study_minutes / 60

    # Determine streak emoji and message
    if study_streak >= 30:
        streak_badge = "🔥💎"
        streak_msg = "LEGENDARY! 30+ day streak!"
    elif study_streak >= 14:
        streak_badge = "🔥⭐"
        streak_msg = "Amazing! 2+ week streak!"
    elif study_streak >= 7:
        streak_badge = "🔥"
        streak_msg = "Great! 1 week streak!"
    elif study_streak >= 3:
        streak_badge = "✨"
        streak_msg = "Building momentum!"
    elif study_streak >= 1:
        streak_badge = "🌱"
        streak_msg = "Keep going!"
    else:
        streak_badge = "💤"
        streak_msg = "Start a new streak today!"

    # Level calculation
    level = min(xp_points // 100, 50) + 1
    xp_to_next = (level * 100) - xp_points

    return f"""📊 **Your Study Stats**

{streak_badge} **Current Streak**: {study_streak} days — {streak_msg}
🏆 **Longest Streak**: {longest_streak} days
📚 **Total Study Time**: {total_hours:.1f} hours
📝 **Quizzes Completed**: {total_quizzes}
⭐ **XP Points**: {xp_points}
🎮 **Level**: {level} ({xp_to_next} XP to next level)"""
