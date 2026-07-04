"""
LUMI Skill: Learning Recommendation
Recommends educational resources, YouTube videos, and tutorials.
Used by Learning Resource Agent and Study Agent.
"""

import logging

logger = logging.getLogger("lumi.skills.recommendation")

# Curated educational YouTube channels by subject
EDUCATIONAL_CHANNELS = {
    "mathematics": [
        {"name": "3Blue1Brown", "url": "https://youtube.com/@3blue1brown", "style": "Visual, intuitive explanations"},
        {"name": "Khan Academy", "url": "https://youtube.com/@khanacademy", "style": "Step-by-step tutorials"},
        {"name": "Professor Leonard", "url": "https://youtube.com/@ProfessorLeonard", "style": "Full college lectures"},
        {"name": "The Organic Chemistry Tutor", "url": "https://youtube.com/@TheOrganicChemistryTutor", "style": "Problem-solving focused"},
        {"name": "Numberphile", "url": "https://youtube.com/@numberphile", "style": "Fun math concepts"},
    ],
    "physics": [
        {"name": "Walter Lewin", "url": "https://youtube.com/@lecturesbywalterlewin.they9259", "style": "Legendary MIT lectures"},
        {"name": "Physics Girl", "url": "https://youtube.com/@physicsgirl", "style": "Engaging experiments"},
        {"name": "Veritasium", "url": "https://youtube.com/@veritasium", "style": "Deep science explainers"},
        {"name": "MinutePhysics", "url": "https://youtube.com/@MinutePhysics", "style": "Quick visual explanations"},
        {"name": "Khan Academy Physics", "url": "https://youtube.com/@khanacademy", "style": "Structured courses"},
    ],
    "chemistry": [
        {"name": "Tyler DeWitt", "url": "https://youtube.com/@tylerdewitt", "style": "Fun, clear explanations"},
        {"name": "Professor Dave Explains", "url": "https://youtube.com/@ProfessorDaveExplains", "style": "Comprehensive tutorials"},
        {"name": "NileRed", "url": "https://youtube.com/@NileRed", "style": "Chemistry experiments"},
        {"name": "The Organic Chemistry Tutor", "url": "https://youtube.com/@TheOrganicChemistryTutor", "style": "Problem-solving"},
    ],
    "biology": [
        {"name": "Amoeba Sisters", "url": "https://youtube.com/@AmoebaSisters", "style": "Animated explanations"},
        {"name": "CrashCourse Biology", "url": "https://youtube.com/@crashcourse", "style": "Fast-paced overviews"},
        {"name": "Ninja Nerd", "url": "https://youtube.com/@NinjaNerdScience", "style": "Detailed science lectures"},
        {"name": "Khan Academy Biology", "url": "https://youtube.com/@khanacademy", "style": "Structured learning"},
    ],
    "computer_science": [
        {"name": "CS50 (Harvard)", "url": "https://youtube.com/@cs50", "style": "World-class CS course"},
        {"name": "freeCodeCamp", "url": "https://youtube.com/@freecodecamp", "style": "Full project tutorials"},
        {"name": "Fireship", "url": "https://youtube.com/@Fireship", "style": "Quick, modern tech explainers"},
        {"name": "The Coding Train", "url": "https://youtube.com/@TheCodingTrain", "style": "Creative coding projects"},
        {"name": "Abdul Bari", "url": "https://youtube.com/@abdul_bari", "style": "DSA and algorithms"},
    ],
    "general": [
        {"name": "CrashCourse", "url": "https://youtube.com/@crashcourse", "style": "Multiple subjects covered"},
        {"name": "TED-Ed", "url": "https://youtube.com/@TEDEd", "style": "Animated educational lessons"},
        {"name": "Kurzgesagt", "url": "https://youtube.com/@kurzgesagt", "style": "Beautiful science animations"},
        {"name": "Khan Academy", "url": "https://youtube.com/@khanacademy", "style": "Free structured courses"},
    ],
}

# Online learning platforms
LEARNING_PLATFORMS = [
    {"name": "Khan Academy", "url": "https://khanacademy.org", "type": "Free courses"},
    {"name": "MIT OpenCourseWare", "url": "https://ocw.mit.edu", "type": "Free university courses"},
    {"name": "Coursera", "url": "https://coursera.org", "type": "University courses (free audit)"},
    {"name": "edX", "url": "https://edx.org", "type": "University courses (free audit)"},
    {"name": "Brilliant.org", "url": "https://brilliant.org", "type": "Interactive problem-solving"},
]


def recommend_youtube_resources(
    topic: str,
    subject: str = "general",
    learning_style: str = "balanced",
    level: str = "intermediate",
) -> str:
    """
    Recommend YouTube educational videos and channels for a topic.

    Args:
        topic: The specific topic to find resources for
        subject: Subject area (math, physics, chemistry, biology, cs, general)
        learning_style: Student's preferred style (visual, reading, practice, balanced)
        level: Academic level (beginner, intermediate, advanced)

    Returns:
        Formatted resource recommendations.
    """
    # Find matching channels
    subject_key = subject.lower().replace(" ", "_")
    channels = EDUCATIONAL_CHANNELS.get(subject_key, EDUCATIONAL_CHANNELS["general"])

    channel_list = "\n".join([
        f"  🎬 **{ch['name']}** — {ch['style']}\n     {ch['url']}"
        for ch in channels
    ])

    style_tips = {
        "visual": "Look for channels with animations, diagrams, and visual demonstrations.",
        "reading": "Supplement videos with the textbook or notes. Use videos for concepts that are hard to visualize.",
        "practice": "Focus on channels with worked examples and problem-solving walkthroughs.",
        "balanced": "Mix visual explainers with practice problem videos.",
    }

    return f"""📺 **YouTube Learning Resources for: {topic}**

**Recommended Channels for {subject.title()}:**
{channel_list}

🔍 **Search YouTube for:** "{topic} explained {level}" or "{topic} tutorial {subject}"

💡 **Study Tip ({learning_style} learner):**
{style_tips.get(learning_style, style_tips['balanced'])}

📝 **How to learn effectively from YouTube:**
1. Watch the video once without pausing to get the overview
2. Watch again, pausing to take notes on key points
3. Try to explain the concept in your own words
4. Practice problems related to what you learned
5. Revisit the video before your exam for quick revision"""


def recommend_learning_resources(
    topic: str,
    subject: str = "general",
    resource_type: str = "all",
) -> str:
    """
    Recommend various learning resources for a topic.

    Args:
        topic: Topic to find resources for
        subject: Subject area
        resource_type: Type of resources - "videos", "courses", "practice", "all"

    Returns:
        A prompt for the LLM to generate tailored recommendations.
    """
    platforms = "\n".join([
        f"  🌐 **{p['name']}** ({p['type']}) — {p['url']}"
        for p in LEARNING_PLATFORMS
    ])

    prompt = f"""Recommend learning resources for a student studying:

📚 **Subject**: {subject}
📝 **Topic**: {topic}
📦 **Resource Type**: {resource_type}

**Available Platforms:**
{platforms}

**Please recommend:**
1. **YouTube Videos**: Suggest 3-5 specific search queries that will find the best educational videos
2. **Online Courses**: Recommend relevant free courses from the platforms above
3. **Practice Resources**: Websites or tools for practice problems
4. **Reading Materials**: Free online textbooks or articles
5. **Study Strategy**: How to use these resources effectively together

Format your recommendations clearly with links where possible.
Prioritize free, high-quality resources.
Consider the student's level and suggest resources from beginner to advanced."""

    return prompt
