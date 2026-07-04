"""
LUMI MCP Server: Educational Resources
Provides educational content metadata, syllabi, and topic prerequisites.
Runs as a standalone FastMCP server.
"""

from fastmcp import FastMCP

mcp = FastMCP("LUMI-Educational-Resource-Server")

# --- Educational content database ---
SUBJECT_DATA = {
    "mathematics": {
        "topics": [
            {"name": "Algebra", "subtopics": ["Linear Equations", "Quadratic Equations", "Polynomials", "Inequalities"], "level": "foundation"},
            {"name": "Geometry", "subtopics": ["Triangles", "Circles", "Coordinate Geometry", "Transformations"], "level": "foundation"},
            {"name": "Trigonometry", "subtopics": ["Ratios", "Identities", "Equations", "Applications"], "level": "intermediate"},
            {"name": "Calculus", "subtopics": ["Limits", "Derivatives", "Integration", "Applications"], "level": "advanced"},
            {"name": "Statistics", "subtopics": ["Mean/Median/Mode", "Probability", "Distributions", "Hypothesis Testing"], "level": "intermediate"},
            {"name": "Linear Algebra", "subtopics": ["Matrices", "Vectors", "Eigenvalues", "Transformations"], "level": "advanced"},
        ],
        "prerequisites": {
            "Calculus": ["Algebra", "Trigonometry"],
            "Trigonometry": ["Geometry", "Algebra"],
            "Linear Algebra": ["Algebra", "Calculus"],
            "Statistics": ["Algebra"],
        }
    },
    "physics": {
        "topics": [
            {"name": "Mechanics", "subtopics": ["Kinematics", "Newton's Laws", "Work & Energy", "Momentum"], "level": "foundation"},
            {"name": "Thermodynamics", "subtopics": ["Heat", "Laws of Thermodynamics", "Entropy", "Processes"], "level": "intermediate"},
            {"name": "Waves & Optics", "subtopics": ["Wave Properties", "Sound", "Light", "Interference"], "level": "intermediate"},
            {"name": "Electricity", "subtopics": ["Circuits", "Ohm's Law", "Capacitance", "Magnetism"], "level": "foundation"},
            {"name": "Modern Physics", "subtopics": ["Quantum Mechanics", "Relativity", "Nuclear Physics", "Atomic Structure"], "level": "advanced"},
        ],
        "prerequisites": {
            "Thermodynamics": ["Mechanics"],
            "Waves & Optics": ["Mechanics"],
            "Modern Physics": ["Mechanics", "Waves & Optics", "Electricity"],
        }
    },
    "chemistry": {
        "topics": [
            {"name": "Atomic Structure", "subtopics": ["Atomic Models", "Electron Configuration", "Periodic Table"], "level": "foundation"},
            {"name": "Chemical Bonding", "subtopics": ["Ionic Bonds", "Covalent Bonds", "Metallic Bonds", "Intermolecular Forces"], "level": "foundation"},
            {"name": "Organic Chemistry", "subtopics": ["Hydrocarbons", "Functional Groups", "Reactions", "Polymers"], "level": "intermediate"},
            {"name": "Physical Chemistry", "subtopics": ["Thermochemistry", "Kinetics", "Equilibrium", "Electrochemistry"], "level": "advanced"},
            {"name": "Inorganic Chemistry", "subtopics": ["Metals", "Coordination Compounds", "Qualitative Analysis"], "level": "intermediate"},
        ],
        "prerequisites": {
            "Chemical Bonding": ["Atomic Structure"],
            "Organic Chemistry": ["Chemical Bonding"],
            "Physical Chemistry": ["Atomic Structure", "Chemical Bonding"],
        }
    },
    "biology": {
        "topics": [
            {"name": "Cell Biology", "subtopics": ["Cell Structure", "Cell Division", "Transport", "Cell Signaling"], "level": "foundation"},
            {"name": "Genetics", "subtopics": ["DNA", "Heredity", "Mutations", "Genetic Engineering"], "level": "intermediate"},
            {"name": "Ecology", "subtopics": ["Ecosystems", "Biodiversity", "Conservation", "Climate"], "level": "intermediate"},
            {"name": "Human Biology", "subtopics": ["Anatomy", "Physiology", "Nutrition", "Disease"], "level": "foundation"},
            {"name": "Evolution", "subtopics": ["Natural Selection", "Speciation", "Fossil Record", "Phylogeny"], "level": "advanced"},
        ],
        "prerequisites": {
            "Genetics": ["Cell Biology"],
            "Evolution": ["Genetics", "Ecology"],
        }
    },
    "computer_science": {
        "topics": [
            {"name": "Programming Fundamentals", "subtopics": ["Variables", "Control Flow", "Functions", "OOP"], "level": "foundation"},
            {"name": "Data Structures", "subtopics": ["Arrays", "Linked Lists", "Trees", "Graphs", "Hash Tables"], "level": "intermediate"},
            {"name": "Algorithms", "subtopics": ["Sorting", "Searching", "Dynamic Programming", "Greedy"], "level": "intermediate"},
            {"name": "Databases", "subtopics": ["SQL", "NoSQL", "Normalization", "Indexing"], "level": "intermediate"},
            {"name": "Web Development", "subtopics": ["HTML/CSS", "JavaScript", "APIs", "Frameworks"], "level": "foundation"},
            {"name": "Machine Learning", "subtopics": ["Regression", "Classification", "Neural Networks", "NLP"], "level": "advanced"},
        ],
        "prerequisites": {
            "Data Structures": ["Programming Fundamentals"],
            "Algorithms": ["Data Structures"],
            "Machine Learning": ["Algorithms", "Statistics"],
        }
    },
}


@mcp.tool()
def search_educational_content(topic: str, subject: str = "", level: str = "") -> dict:
    """
    Search for educational content by topic.

    Args:
        topic: The topic to search for
        subject: Filter by subject (math, physics, chemistry, biology, cs)
        level: Filter by level (foundation, intermediate, advanced)

    Returns:
        Matching educational content with metadata.
    """
    results = []

    subjects_to_search = (
        {subject.lower(): SUBJECT_DATA[subject.lower()]}
        if subject.lower() in SUBJECT_DATA
        else SUBJECT_DATA
    )

    for subj_name, subj_data in subjects_to_search.items():
        for t in subj_data["topics"]:
            topic_lower = topic.lower()
            if (topic_lower in t["name"].lower() or
                any(topic_lower in st.lower() for st in t["subtopics"])):
                if level and t["level"] != level.lower():
                    continue
                results.append({
                    "subject": subj_name,
                    "topic": t["name"],
                    "subtopics": t["subtopics"],
                    "level": t["level"],
                    "prerequisites": subj_data.get("prerequisites", {}).get(t["name"], []),
                })

    return {
        "query": topic,
        "results_count": len(results),
        "results": results,
    }


@mcp.tool()
def get_subject_syllabus(subject: str, level: str = "") -> dict:
    """
    Get the structured syllabus/curriculum for a subject.

    Args:
        subject: The subject (mathematics, physics, chemistry, biology, computer_science)
        level: Optional filter by level

    Returns:
        Full syllabus with topics, subtopics, and levels.
    """
    subject_key = subject.lower().replace(" ", "_")
    if subject_key not in SUBJECT_DATA:
        return {"error": f"Subject '{subject}' not found. Available: {list(SUBJECT_DATA.keys())}"}

    data = SUBJECT_DATA[subject_key]
    topics = data["topics"]
    if level:
        topics = [t for t in topics if t["level"] == level.lower()]

    return {
        "subject": subject_key,
        "total_topics": len(topics),
        "topics": topics,
        "prerequisites_map": data.get("prerequisites", {}),
    }


@mcp.tool()
def get_topic_prerequisites(topic: str, subject: str = "") -> dict:
    """
    Get prerequisite topics for a given topic.

    Args:
        topic: The topic to find prerequisites for
        subject: The subject area (helps narrow search)

    Returns:
        List of prerequisite topics.
    """
    results = []

    for subj_name, subj_data in SUBJECT_DATA.items():
        if subject and subj_name != subject.lower():
            continue
        prereqs = subj_data.get("prerequisites", {})
        if topic in prereqs:
            results.append({
                "subject": subj_name,
                "topic": topic,
                "prerequisites": prereqs[topic],
            })

    return {
        "topic": topic,
        "prerequisite_chains": results,
    }


@mcp.tool()
def get_study_tips(topic: str, learning_style: str = "balanced") -> dict:
    """
    Get study tips for a specific topic and learning style.

    Args:
        topic: The topic being studied
        learning_style: Student's learning style (visual, reading, practice, balanced)

    Returns:
        Personalized study tips.
    """
    tips = {
        "visual": [
            "Watch animated explainer videos on YouTube",
            "Create mind maps and diagrams",
            "Use color-coded notes",
            "Draw out processes and relationships",
            "Use flashcards with images",
        ],
        "reading": [
            "Read the textbook chapter before class",
            "Take detailed written notes",
            "Summarize concepts in your own words",
            "Read multiple sources for different perspectives",
            "Create study guides from your notes",
        ],
        "practice": [
            "Work through practice problems immediately after learning",
            "Use spaced repetition for review",
            "Teach the concept to someone else",
            "Take practice quizzes regularly",
            "Apply concepts to real-world scenarios",
        ],
        "balanced": [
            "Start with a video overview, then read the details",
            "Take notes and create flashcards",
            "Practice problems after understanding the theory",
            "Teach the concept to solidify understanding",
            "Review regularly using spaced repetition",
        ],
    }

    return {
        "topic": topic,
        "learning_style": learning_style,
        "tips": tips.get(learning_style, tips["balanced"]),
        "general_advice": "Break study sessions into 25-30 minute focused blocks with 5-minute breaks (Pomodoro Technique).",
    }


if __name__ == "__main__":
    mcp.run()
