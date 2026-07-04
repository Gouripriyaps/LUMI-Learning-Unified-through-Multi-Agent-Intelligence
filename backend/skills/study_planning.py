"""
LUMI Skill: Study Planning
Creates study schedules, daily plans, and revision timetables.
Used by the Planner Agent.
"""

import logging
from datetime import datetime, timedelta

logger = logging.getLogger("lumi.skills.planning")


def create_study_plan(
    subjects: str,
    exam_dates: str = "",
    daily_hours: float = 4.0,
    plan_type: str = "weekly",
    preferences: str = "",
    weak_topics: str = "",
) -> str:
    """
    Create a personalized study plan.

    Args:
        subjects: Comma-separated list of subjects (e.g., "Math, Physics, Chemistry")
        exam_dates: Comma-separated exam dates (e.g., "Math:2026-07-15, Physics:2026-07-20")
        daily_hours: Available study hours per day
        plan_type: Type of plan - "daily", "weekly", "revision", "exam_prep"
        preferences: Student's study preferences (e.g., "prefers morning study, visual learner")
        weak_topics: Areas that need more focus

    Returns:
        A prompt for the LLM to create a structured study plan.
    """
    today = datetime.now().strftime("%Y-%m-%d")

    prompt = f"""Create a personalized study plan with these details:

📅 **Plan Type**: {plan_type.upper()}
📅 **Starting Date**: {today}
📚 **Subjects**: {subjects}
{"📋 **Exam Dates**: " + exam_dates if exam_dates else ""}
⏰ **Available Hours/Day**: {daily_hours} hours
{"🎯 **Weak Areas (need more time)**: " + weak_topics if weak_topics else ""}
{"👤 **Student Preferences**: " + preferences if preferences else ""}

**Presentation Instructions:**
1. First, present the study plan in a highly readable, student-friendly Markdown format. Use clear headings, bullet points, and formatted Markdown tables for the daily schedules. Include study/break times, subjects, specific topics, activities, and priorities.
2. At the end of your response, output the exact same plan in the following JSON format enclosed inside a collapsible HTML details tag:
<details>
<summary>🛠️ Click to expand structured JSON data</summary>

```json
{{
    "plan_title": "Study Plan - [type]",
    "plan_type": "{plan_type}",
    "start_date": "{today}",
    "end_date": "calculated based on exams or plan type",
    "daily_hours": {daily_hours},
    "schedule": {{
        "YYYY-MM-DD": [
            {{
                "time_slot": "09:00 - 10:30",
                "subject": "Mathematics",
                "topic": "Quadratic Equations",
                "activity": "study",
                "duration_minutes": 90,
                "priority": "high"
            }}
        ]
    }},
    "weekly_overview": {{
        "subject_hours": {{"Math": 8, "Physics": 6}},
        "focus_areas": ["topic1", "topic2"]
    }},
    "tips": [
        "Study tip 1",
        "Study tip 2"
    ]
}}
```

</details>

**Planning Rules:**
1. Allocate more time to weak areas and upcoming exams
2. Include breaks (5-10 min every 45-50 min of study)
3. Alternate between subjects to prevent fatigue
4. Schedule harder subjects during peak focus hours (morning/early afternoon)
5. Include revision slots for previously studied material
6. For exam_prep: use spaced repetition (review after 1, 3, 7 days)
7. Keep sessions between 45-90 minutes each
8. Include at least 1 practice/quiz session per subject per week"""

    return prompt


def generate_daily_tasks(
    subjects: str,
    daily_hours: float = 4.0,
    priorities: str = "",
    completed_yesterday: str = "",
) -> str:
    """
    Generate a task list for today's study session.

    Args:
        subjects: Subjects to cover today
        daily_hours: Available study hours
        priorities: What to prioritize today
        completed_yesterday: What was completed yesterday (for continuity)

    Returns:
        A prompt for generating today's task list.
    """
    today = datetime.now().strftime("%A, %B %d, %Y")

    prompt = f"""Create today's study task list:

📅 **Date**: {today}
📚 **Subjects**: {subjects}
⏰ **Available Hours**: {daily_hours}
{"🎯 **Priorities**: " + priorities if priorities else ""}
{"✅ **Completed Yesterday**: " + completed_yesterday if completed_yesterday else ""}

**Presentation Instructions:**
1. First, present today's tasks in a highly readable Markdown format with interactive checkboxes (e.g. `- [ ] Task details`). Use a clear schedule layout with times, subjects, and priorities.
2. At the end of your response, output the exact same task list in the following JSON format enclosed inside a collapsible HTML details tag:
<details>
<summary>🛠️ Click to expand structured JSON data</summary>

```json
{{
    "date": "{today}",
    "total_hours": {daily_hours},
    "tasks": [
        {{
            "id": 1,
            "time": "09:00 - 10:00",
            "subject": "Mathematics",
            "task": "Review Chapter 5: Integration",
            "type": "study",
            "duration_minutes": 60,
            "priority": "high",
            "completed": false
        }},
        {{
            "id": 2,
            "time": "10:00 - 10:10",
            "subject": "Break",
            "task": "Short break - stretch and hydrate",
            "type": "break",
            "duration_minutes": 10,
            "priority": "medium",
            "completed": false
        }}
    ],
    "motivation": "An encouraging message for today"
}}
```

</details>

Include a mix of study, practice, and break tasks.
End with a review/reflection task."""

    return prompt
