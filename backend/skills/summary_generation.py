"""
LUMI Skill: Summary Generation
Creates concise summaries, revision notes, and formula sheets.
Reusable across Notes Agent and Study Agent.
"""

import logging

logger = logging.getLogger("lumi.skills.summary")


def generate_summary(
    content: str,
    style: str = "bullet_points",
    max_length: str = "medium",
    subject: str = "",
    topic: str = "",
) -> str:
    """
    Generate a concise summary of study material.

    Args:
        content: The content to summarize (text from notes, textbook, etc.)
        style: Summary style - "bullet_points", "paragraph", "cornell_notes", "mind_map"
        max_length: Length preference - "short" (100 words), "medium" (300 words), "long" (500 words)
        subject: Subject area for context
        topic: Specific topic for context

    Returns:
        A prompt for the LLM to generate the summary.
    """
    length_guide = {
        "short": "Keep it under 100 words. Focus on the most critical points only.",
        "medium": "Aim for about 300 words. Cover all key concepts with brief explanations.",
        "long": "Up to 500 words. Include examples and connections between concepts.",
    }

    style_guide = {
        "bullet_points": """Format as organized bullet points:
• Use main bullets (•) for key concepts
  ◦ Use sub-bullets for details and examples
  ◦ Keep each point concise (1-2 sentences)
• Group related points under clear headings""",
        "paragraph": "Write as clear, connected paragraphs. Start with an overview, then cover each key concept.",
        "cornell_notes": """Use Cornell Notes format:
**Cue Column** (left): Key questions and terms
**Notes Column** (right): Detailed notes and explanations
**Summary** (bottom): 2-3 sentence overall summary""",
        "mind_map": """Format as a text-based mind map:
[Central Topic]
├── Branch 1: Key Concept
│   ├── Detail 1
│   └── Detail 2
├── Branch 2: Key Concept
│   ├── Detail 1
│   └── Detail 2
└── Branch 3: Key Concept""",
    }

    prompt = f"""Create a study summary with the following specifications:

📚 **Subject**: {subject or 'Not specified'}
📝 **Topic**: {topic or 'Not specified'}
📏 **Length**: {max_length.upper()} — {length_guide.get(max_length, length_guide['medium'])}
🎨 **Style**: {style_guide.get(style, style_guide['bullet_points'])}

**Content to summarize:**
{content[:5000]}

**Requirements:**
1. Highlight the most important concepts and definitions
2. Include key formulas, dates, or facts if relevant
3. Use clear, student-friendly language
4. Add memory aids (mnemonics, analogies) where helpful
5. End with 2-3 review questions the student should be able to answer after reading"""

    return prompt


def generate_formula_sheet(
    subject: str,
    topics: str,
    level: str = "intermediate",
) -> str:
    """
    Generate a formula/reference sheet for a subject.

    Args:
        subject: The subject (e.g., "Physics", "Mathematics", "Chemistry")
        topics: Comma-separated list of topics to cover
        level: Academic level - "basic", "intermediate", "advanced"

    Returns:
        A prompt for the LLM to generate the formula sheet.
    """
    prompt = f"""Create a comprehensive formula/reference sheet:

📚 **Subject**: {subject}
📝 **Topics**: {topics}
📊 **Level**: {level.upper()}

**Format:**
Organize the formulas by topic. For each formula:
1. **Formula name** — what it's used for
2. **Formula**: Write it clearly
3. **Variables**: Define each variable
4. **When to use**: Brief note on when this formula applies
5. **Example**: One quick example with numbers

Group formulas under clear topic headings.
Include any important constants or conversion factors.
Add "💡 Tips" for common mistakes to avoid."""

    return prompt


def generate_revision_notes(
    topic: str,
    subject: str = "",
    exam_focus: bool = False,
) -> str:
    """
    Generate exam-focused revision notes.

    Args:
        topic: Topic to create revision notes for
        subject: Subject area
        exam_focus: If True, emphasize exam-relevant content

    Returns:
        A prompt for the LLM to generate revision notes.
    """
    exam_note = ""
    if exam_focus:
        exam_note = """
**EXAM FOCUS**: Prioritize:
- Frequently tested concepts
- Common exam question patterns
- Tricky areas where students often lose marks
- Key definitions that must be memorized exactly
- Important diagrams or processes to know"""

    prompt = f"""Create concise revision notes for exam preparation:

📚 **Subject**: {subject or 'General'}
📝 **Topic**: {topic}
{exam_note}

**Structure:**
## Key Definitions
List all important terms and their precise definitions.

## Core Concepts
Explain the main ideas in simple, memorable language.

## Important Formulas/Facts
List all must-know formulas, dates, or facts.

## Common Mistakes
⚠️ List common errors students make with this topic.

## Quick Memory Aids
🧠 Mnemonics, acronyms, or analogies to help remember.

## Practice Questions
📝 3-5 questions a student should be able to answer after revising.

Keep it concise and scannable — a student should be able to review this in 10-15 minutes."""

    return prompt
