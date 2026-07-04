"""
LUMI MCP Server: YouTube Resources
Provides educational YouTube video recommendations.
Runs as a standalone FastMCP server.
"""

from fastmcp import FastMCP

mcp = FastMCP("LUMI-YouTube-Resource-Server")

# Curated educational video database
VIDEO_DATABASE = {
    "algebra": [
        {"title": "Algebra Basics: What Is Algebra?", "channel": "Math Antics", "url": "https://youtube.com/results?search_query=algebra+basics+math+antics", "duration": "11 min", "level": "beginner"},
        {"title": "Algebra Full Course", "channel": "freeCodeCamp", "url": "https://youtube.com/results?search_query=algebra+full+course+freecodecamp", "duration": "2.5 hrs", "level": "comprehensive"},
        {"title": "Solving Linear Equations", "channel": "Khan Academy", "url": "https://youtube.com/results?search_query=solving+linear+equations+khan+academy", "duration": "15 min", "level": "beginner"},
    ],
    "calculus": [
        {"title": "Essence of Calculus", "channel": "3Blue1Brown", "url": "https://youtube.com/results?search_query=essence+of+calculus+3blue1brown", "duration": "17 min", "level": "visual"},
        {"title": "Calculus 1 Full Course", "channel": "Professor Leonard", "url": "https://youtube.com/results?search_query=calculus+1+professor+leonard", "duration": "Full course", "level": "comprehensive"},
        {"title": "Limits and Continuity", "channel": "The Organic Chemistry Tutor", "url": "https://youtube.com/results?search_query=limits+continuity+organic+chemistry+tutor", "duration": "30 min", "level": "intermediate"},
    ],
    "physics": [
        {"title": "Physics 101", "channel": "CrashCourse", "url": "https://youtube.com/results?search_query=physics+101+crash+course", "duration": "10 min", "level": "overview"},
        {"title": "Newton's Laws of Motion", "channel": "Walter Lewin MIT", "url": "https://youtube.com/results?search_query=newtons+laws+walter+lewin", "duration": "50 min", "level": "advanced"},
        {"title": "All of Physics in 15 Minutes", "channel": "Domain of Science", "url": "https://youtube.com/results?search_query=map+of+physics+domain+of+science", "duration": "15 min", "level": "overview"},
    ],
    "chemistry": [
        {"title": "Chemistry Basics", "channel": "Tyler DeWitt", "url": "https://youtube.com/results?search_query=chemistry+basics+tyler+dewitt", "duration": "12 min", "level": "beginner"},
        {"title": "Organic Chemistry Introduction", "channel": "Professor Dave Explains", "url": "https://youtube.com/results?search_query=organic+chemistry+intro+professor+dave", "duration": "20 min", "level": "intermediate"},
    ],
    "biology": [
        {"title": "Biology: Cell Structure", "channel": "Amoeba Sisters", "url": "https://youtube.com/results?search_query=cell+structure+amoeba+sisters", "duration": "8 min", "level": "beginner"},
        {"title": "DNA Explained", "channel": "Kurzgesagt", "url": "https://youtube.com/results?search_query=dna+explained+kurzgesagt", "duration": "10 min", "level": "visual"},
    ],
    "programming": [
        {"title": "Python for Beginners", "channel": "freeCodeCamp", "url": "https://youtube.com/results?search_query=python+beginners+freecodecamp", "duration": "4.5 hrs", "level": "beginner"},
        {"title": "Data Structures Easy to Advanced", "channel": "freeCodeCamp", "url": "https://youtube.com/results?search_query=data+structures+freecodecamp", "duration": "8 hrs", "level": "comprehensive"},
        {"title": "100 Seconds of Code", "channel": "Fireship", "url": "https://youtube.com/results?search_query=100+seconds+of+code+fireship", "duration": "Various", "level": "quick"},
    ],
    "recursion": [
        {"title": "Recursion in Programming - Full Course", "channel": "freeCodeCamp", "url": "https://youtube.com/results?search_query=recursion+programming+full+course", "duration": "2 hrs", "level": "comprehensive"},
        {"title": "5 Simple Steps for Solving Any Recursive Problem", "channel": "Reducible", "url": "https://youtube.com/results?search_query=recursive+problem+solving+steps", "duration": "21 min", "level": "intermediate"},
        {"title": "Recursion Explained Simply", "channel": "Web Dev Simplified", "url": "https://youtube.com/results?search_query=recursion+explained+simply", "duration": "10 min", "level": "beginner"},
    ],
}


@mcp.tool()
def search_youtube_educational(query: str, level: str = "", max_results: int = 5) -> dict:
    """
    Search for educational YouTube videos on a topic.

    Args:
        query: Search query for educational videos
        level: Filter by level (beginner, intermediate, advanced, comprehensive)
        max_results: Maximum number of results to return

    Returns:
        List of recommended educational videos.
    """
    results = []
    query_lower = query.lower()

    # Search through database
    for topic, videos in VIDEO_DATABASE.items():
        if query_lower in topic or topic in query_lower:
            for video in videos:
                if level and video["level"] != level.lower():
                    continue
                results.append({**video, "matched_topic": topic})

    # Generate search URLs if no direct matches
    if not results:
        search_url = f"https://youtube.com/results?search_query={query.replace(' ', '+')}"
        results.append({
            "title": f"Search YouTube: {query}",
            "channel": "YouTube Search",
            "url": search_url,
            "duration": "Various",
            "level": "all",
            "matched_topic": query,
        })

    return {
        "query": query,
        "results_count": min(len(results), max_results),
        "videos": results[:max_results],
        "search_url": f"https://youtube.com/results?search_query={query.replace(' ', '+')}+tutorial",
    }


@mcp.tool()
def get_channel_recommendations(subject: str) -> dict:
    """
    Get recommended educational YouTube channels for a subject.

    Args:
        subject: The subject area (math, physics, chemistry, biology, cs)

    Returns:
        List of recommended channels with descriptions.
    """
    channels = {
        "mathematics": [
            {"name": "3Blue1Brown", "subscribers": "6M+", "style": "Visual, intuitive math", "best_for": "Understanding concepts deeply"},
            {"name": "Khan Academy", "subscribers": "8M+", "style": "Step-by-step courses", "best_for": "Structured learning path"},
            {"name": "Professor Leonard", "subscribers": "2M+", "style": "Full college lectures", "best_for": "Complete course coverage"},
            {"name": "Numberphile", "subscribers": "4M+", "style": "Fun number theory", "best_for": "Building math curiosity"},
        ],
        "physics": [
            {"name": "Veritasium", "subscribers": "15M+", "style": "Deep science", "best_for": "Conceptual understanding"},
            {"name": "MinutePhysics", "subscribers": "5M+", "style": "Quick animations", "best_for": "Quick topic overviews"},
            {"name": "Physics Girl", "subscribers": "2M+", "style": "Experiments", "best_for": "Seeing physics in action"},
        ],
        "chemistry": [
            {"name": "Tyler DeWitt", "subscribers": "1M+", "style": "Fun explanations", "best_for": "Making chemistry fun"},
            {"name": "NileRed", "subscribers": "5M+", "style": "Chemistry experiments", "best_for": "Seeing reactions in action"},
            {"name": "Professor Dave Explains", "subscribers": "3M+", "style": "Clear tutorials", "best_for": "Complete topic coverage"},
        ],
        "biology": [
            {"name": "Amoeba Sisters", "subscribers": "2M+", "style": "Animated biology", "best_for": "Visual learners"},
            {"name": "CrashCourse", "subscribers": "15M+", "style": "Fast-paced overviews", "best_for": "Quick revision"},
            {"name": "Ninja Nerd", "subscribers": "3M+", "style": "Detailed lectures", "best_for": "Deep understanding"},
        ],
        "computer_science": [
            {"name": "CS50 Harvard", "subscribers": "4M+", "style": "University course", "best_for": "Comprehensive CS education"},
            {"name": "Fireship", "subscribers": "3M+", "style": "Quick tech explainers", "best_for": "Staying current"},
            {"name": "freeCodeCamp", "subscribers": "9M+", "style": "Full courses", "best_for": "Project-based learning"},
        ],
    }

    subject_key = subject.lower().replace(" ", "_")
    if subject_key not in channels:
        # Return general recommendations
        subject_key = "mathematics"

    return {
        "subject": subject,
        "channels": channels.get(subject_key, channels["mathematics"]),
    }


if __name__ == "__main__":
    mcp.run()
