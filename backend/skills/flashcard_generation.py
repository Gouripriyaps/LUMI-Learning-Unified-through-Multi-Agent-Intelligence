"""
LUMI Skill: Flashcard Generation
Creates flashcards and summary cards for revision.
Used by Notes Agent.
"""

import logging

logger = logging.getLogger("lumi.skills.flashcards")


def generate_flashcards(
    content: str,
    topic: str = "",
    subject: str = "",
    num_cards: int = 10,
    card_style: str = "standard",
) -> str:
    """
    Generate flashcards from study content.

    Args:
        content: The study content to create flashcards from
        topic: Topic name for the flashcard set
        subject: Subject area
        num_cards: Number of flashcards to generate (1-30)
        card_style: Style of cards - "standard", "cloze_deletion", "qa"

    Returns:
        A prompt for the LLM to generate flashcards.
    """
    num_cards = max(1, min(30, num_cards))

    style_guide = {
        "standard": "Create traditional front/back flashcards. Front: term, concept, or question. Back: definition, explanation, or answer.",
        "cloze_deletion": "Create fill-in-the-blank cards. Front: A sentence with a key term replaced by '___'. Back: The complete sentence with the answer highlighted.",
        "qa": "Create question-answer pairs. Front: A specific question testing understanding. Back: A concise, complete answer.",
    }

    prompt = f"""Generate {num_cards} flashcards from this study material:

📚 **Subject**: {subject or 'General'}
📝 **Topic**: {topic or 'Not specified'}
🎴 **Style**: {style_guide.get(card_style, style_guide['standard'])}

**Source Material:**
{content[:5000]}

**Generate flashcards as JSON:**
{{
    "flashcard_set": {{
        "title": "Flashcards: {topic or 'Study Set'}",
        "subject": "{subject}",
        "total_cards": {num_cards},
        "cards": [
            {{
                "id": 1,
                "front": "Question or term on the front of the card",
                "back": "Answer or definition on the back",
                "difficulty": "easy/medium/hard",
                "category": "A sub-category if applicable"
            }}
        ]
    }}
}}

**Flashcard Best Practices:**
1. One concept per card (atomic)
2. Front should be specific and unambiguous
3. Back should be concise but complete
4. Include key formulas, dates, or definitions
5. Order from fundamental to advanced concepts
6. Avoid simple yes/no questions"""

    return prompt


def create_summary_cards(
    topic: str,
    key_points: str = "",
    subject: str = "",
    num_cards: int = 5,
) -> str:
    """
    Create visual summary cards (cheat-sheet style).

    Args:
        topic: Topic for summary cards
        key_points: Key points to include
        subject: Subject area
        num_cards: Number of summary cards

    Returns:
        A prompt for the LLM to create summary cards.
    """
    prompt = f"""Create {num_cards} visual summary cards for quick revision:

📚 **Subject**: {subject or 'General'}
📝 **Topic**: {topic}
{"📌 **Key Points to Cover**: " + key_points if key_points else ""}

**Format each card as:**
{{
    "summary_cards": [
        {{
            "id": 1,
            "title": "Card Title",
            "icon": "relevant emoji",
            "key_concept": "The main idea in 1-2 sentences",
            "details": [
                "Important detail 1",
                "Important detail 2",
                "Important detail 3"
            ],
            "formula": "Any relevant formula (if applicable)",
            "memory_tip": "A mnemonic or analogy to remember this",
            "example": "A quick example"
        }}
    ]
}}

Make each card self-contained and visually distinct.
Think of these as mini study posters the student can quickly scan before an exam."""

    return prompt
