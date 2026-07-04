"""
LUMI Skill: Quiz Generation
Generates quizzes, MCQs, and mock exams with adaptive difficulty.
Reusable across Quiz Agent and Study Agent.
"""

import json
import logging
from typing import Optional

logger = logging.getLogger("lumi.skills.quiz")


def generate_quiz(
    topic: str,
    subject: str = "",
    difficulty: str = "medium",
    num_questions: int = 5,
    question_type: str = "mcq",
    student_context: str = "",
) -> str:
    """
    Generate a structured quiz on a given topic.

    Args:
        topic: The topic to quiz on (e.g., "Photosynthesis", "Quadratic Equations")
        subject: The broader subject area (e.g., "Biology", "Mathematics")
        difficulty: Quiz difficulty - "easy", "medium", or "hard"
        num_questions: Number of questions to generate (1-20)
        question_type: Type of questions - "mcq", "short_answer", "true_false", or "mixed"
        student_context: Optional context about student's level and weak areas

    Returns:
        A structured quiz prompt that the LLM will use to generate questions.
    """
    num_questions = max(1, min(20, num_questions))

    difficulty_guidelines = {
        "easy": "Use simple language, test basic recall and understanding. Focus on definitions and simple concepts.",
        "medium": "Test application and analysis. Include scenario-based questions requiring concept application.",
        "hard": "Test synthesis and evaluation. Include multi-step problems, edge cases, and deeper conceptual questions.",
    }

    type_instructions = {
        "mcq": "Generate Multiple Choice Questions with 4 options (A, B, C, D). Only one option should be correct.",
        "short_answer": "Generate short-answer questions that require 1-3 sentence responses.",
        "true_false": "Generate True/False questions with explanations for the correct answer.",
        "mixed": "Generate a mix of MCQ (60%), short-answer (20%), and true/false (20%) questions.",
    }

    prompt = f"""Generate a quiz with the following specifications:

📚 **Subject**: {subject or 'General'}
📝 **Topic**: {topic}
⚡ **Difficulty**: {difficulty.upper()}
🔢 **Questions**: {num_questions}
📋 **Type**: {question_type.upper()}

**Difficulty Guidelines**: {difficulty_guidelines.get(difficulty, difficulty_guidelines['medium'])}
**Question Format**: {type_instructions.get(question_type, type_instructions['mcq'])}

{"**Student Context**: " + student_context if student_context else ""}

Please format your response as a valid JSON object with this structure:
{{
    "quiz_title": "Quiz on [Topic]",
    "subject": "{subject}",
    "topic": "{topic}",
    "difficulty": "{difficulty}",
    "total_questions": {num_questions},
    "questions": [
        {{
            "id": 1,
            "type": "mcq",
            "question": "Question text here?",
            "options": ["A) Option 1", "B) Option 2", "C) Option 3", "D) Option 4"],
            "correct_answer": "A",
            "explanation": "Brief explanation of why this is correct.",
            "hint": "A helpful hint for struggling students."
        }}
    ]
}}

For short_answer type, omit the "options" field and set correct_answer to the expected answer text.
For true_false type, set options to ["True", "False"].

Make questions educational and progressively challenging. Each question should test a different aspect of the topic."""

    return prompt


def evaluate_quiz_answers(
    quiz_data: str,
    student_answers: str,
) -> str:
    """
    Evaluate student's quiz answers and provide detailed feedback.

    Args:
        quiz_data: The original quiz JSON data (as string)
        student_answers: Student's answers as a JSON string, e.g. '{{"1": "A", "2": "C"}}'

    Returns:
        Evaluation prompt for the LLM to score and provide feedback.
    """
    prompt = f"""Evaluate the following quiz answers and provide detailed feedback:

**Original Quiz:**
{quiz_data}

**Student's Answers:**
{student_answers}

Please provide your evaluation in this JSON format:
{{
    "total_questions": <number>,
    "correct_answers": <number>,
    "score_percentage": <number>,
    "grade": "A/B/C/D/F",
    "results": [
        {{
            "question_id": 1,
            "student_answer": "their answer",
            "correct_answer": "correct answer",
            "is_correct": true/false,
            "feedback": "Specific feedback explaining why right/wrong",
            "learning_tip": "A tip to help remember this concept"
        }}
    ],
    "overall_feedback": "Encouraging overall feedback",
    "areas_to_review": ["topic 1", "topic 2"],
    "strength_areas": ["topic 3"]
}}

Be encouraging but honest. Highlight what the student did well and where they need to improve.
Provide actionable learning tips for incorrect answers."""

    return prompt
