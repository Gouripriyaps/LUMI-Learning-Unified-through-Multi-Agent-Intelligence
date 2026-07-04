"""
LUMI MCP Server: Calendar
Provides exam scheduling, timetable management, and study schedule generation.
Runs as a standalone FastMCP server.
"""

import json
from datetime import datetime, timedelta
from fastmcp import FastMCP

mcp = FastMCP("LUMI-Calendar-Server")

# In-memory calendar store (per session, resets on restart)
_calendar_store: dict = {"exams": [], "events": [], "study_blocks": []}


@mcp.tool()
def add_exam(subject: str, title: str, exam_date: str, topics: str = "", importance: str = "medium") -> dict:
    """
    Add an exam to the student's calendar.

    Args:
        subject: Subject of the exam (e.g., "Mathematics")
        title: Title of the exam (e.g., "Midterm Exam")
        exam_date: Date of the exam in YYYY-MM-DD format
        topics: Comma-separated list of topics covered
        importance: Importance level (low, medium, high, critical)

    Returns:
        Confirmation with exam details and days remaining.
    """
    try:
        exam_dt = datetime.strptime(exam_date, "%Y-%m-%d")
        days_until = (exam_dt - datetime.now()).days
    except ValueError:
        return {"error": "Invalid date format. Please use YYYY-MM-DD."}

    exam_entry = {
        "id": len(_calendar_store["exams"]) + 1,
        "subject": subject,
        "title": title,
        "date": exam_date,
        "topics": [t.strip() for t in topics.split(",")] if topics else [],
        "importance": importance,
        "days_until": max(0, days_until),
        "is_past": days_until < 0,
    }

    _calendar_store["exams"].append(exam_entry)

    return {
        "status": "success",
        "message": f"✅ Exam added: {title} ({subject}) on {exam_date}",
        "exam": exam_entry,
        "alert": f"⏰ {days_until} days until this exam!" if days_until > 0 else "⚠️ This exam date has passed!",
    }


@mcp.tool()
def get_upcoming_exams(days_ahead: int = 30) -> dict:
    """
    Get upcoming exams within a specified number of days.

    Args:
        days_ahead: Number of days to look ahead (default 30)

    Returns:
        List of upcoming exams sorted by date.
    """
    now = datetime.now()
    cutoff = now + timedelta(days=days_ahead)

    upcoming = []
    for exam in _calendar_store["exams"]:
        try:
            exam_dt = datetime.strptime(exam["date"], "%Y-%m-%d")
            if now <= exam_dt <= cutoff:
                exam["days_until"] = (exam_dt - now).days
                upcoming.append(exam)
        except ValueError:
            continue

    upcoming.sort(key=lambda x: x["date"])

    return {
        "period": f"Next {days_ahead} days",
        "total_exams": len(upcoming),
        "exams": upcoming,
        "next_exam": upcoming[0] if upcoming else None,
    }


@mcp.tool()
def create_study_schedule(
    subjects: str,
    daily_hours: float = 4.0,
    start_date: str = "",
    end_date: str = "",
    priorities: str = "",
) -> dict:
    """
    Generate an optimized study schedule.

    Args:
        subjects: Comma-separated list of subjects
        daily_hours: Available study hours per day
        start_date: Start date (YYYY-MM-DD), defaults to today
        end_date: End date (YYYY-MM-DD), defaults to 7 days from start
        priorities: Comma-separated list of priority subjects

    Returns:
        A structured weekly study schedule.
    """
    if not start_date:
        start_date = datetime.now().strftime("%Y-%m-%d")
    if not end_date:
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_date = (start_dt + timedelta(days=7)).strftime("%Y-%m-%d")

    subject_list = [s.strip() for s in subjects.split(",")]
    priority_list = [p.strip() for p in priorities.split(",")] if priorities else []

    # Build schedule
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    total_days = (end_dt - start_dt).days + 1

    schedule = {}
    for day_offset in range(total_days):
        current_date = start_dt + timedelta(days=day_offset)
        date_str = current_date.strftime("%Y-%m-%d")
        day_name = current_date.strftime("%A")

        # Distribute subjects across the day
        session_duration = 60  # minutes per session
        sessions_per_day = int(daily_hours * 60 / session_duration)
        hour = 9  # Start at 9 AM

        day_tasks = []
        for i in range(sessions_per_day):
            subject = subject_list[i % len(subject_list)]
            # Give more time to priority subjects
            is_priority = subject.lower() in [p.lower() for p in priority_list]

            day_tasks.append({
                "time_slot": f"{hour:02d}:00 - {hour + 1:02d}:00",
                "subject": subject,
                "activity": "study",
                "duration_minutes": session_duration,
                "priority": "high" if is_priority else "medium",
            })
            hour += 1

            # Add break every 2 sessions
            if (i + 1) % 2 == 0 and i < sessions_per_day - 1:
                day_tasks.append({
                    "time_slot": f"{hour:02d}:00 - {hour:02d}:10",
                    "subject": "Break",
                    "activity": "break",
                    "duration_minutes": 10,
                    "priority": "medium",
                })

        schedule[date_str] = {
            "day": day_name,
            "tasks": day_tasks,
        }

    _calendar_store["study_blocks"] = schedule

    return {
        "status": "success",
        "title": f"Study Schedule: {start_date} to {end_date}",
        "subjects": subject_list,
        "daily_hours": daily_hours,
        "total_days": total_days,
        "schedule": schedule,
    }


@mcp.tool()
def get_today_schedule() -> dict:
    """
    Get today's study schedule.

    Returns:
        Today's study tasks and upcoming exams.
    """
    today = datetime.now().strftime("%Y-%m-%d")

    today_tasks = _calendar_store["study_blocks"].get(today, {})

    # Get exams in next 7 days
    next_week = datetime.now() + timedelta(days=7)
    urgent_exams = []
    for exam in _calendar_store["exams"]:
        try:
            exam_dt = datetime.strptime(exam["date"], "%Y-%m-%d")
            if datetime.now() <= exam_dt <= next_week:
                exam["days_until"] = (exam_dt - datetime.now()).days
                urgent_exams.append(exam)
        except ValueError:
            continue

    return {
        "date": today,
        "day": datetime.now().strftime("%A"),
        "schedule": today_tasks,
        "urgent_exams": urgent_exams,
        "has_schedule": bool(today_tasks),
    }


if __name__ == "__main__":
    mcp.run()
