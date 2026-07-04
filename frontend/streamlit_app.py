"""
LUMI Frontend — Streamlit Dashboard
Your AI Study Bestie for Learning, Wellness, and Exam Success
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime, timedelta

import os

# --- Configuration ---
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
LUMI_VERSION = "1.0.0"

# --- Page Config ---
st.set_page_config(
    page_title="LUMI — AI Study Bestie",
    page_icon="🌟",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS ---
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Outfit:wght@400;500;600;700;800&display=swap');

    /* Root Variables - ChatGPT Theme */
    :root {
        --primary: #10a37f;
        --primary-light: #2a2b32;
        --primary-dark: #1a7f64;
        --secondary: #c5c5d2;
        --accent: #f29900;
        --success: #19c37d;
        --danger: #ef4444;
        --bg-dark: #212121;
        --bg-card: #2f2f2f;
        --bg-card-hover: #353740;
        --text-primary: #ececf1;
        --text-secondary: #c5c5d2;
        --gradient-1: linear-gradient(90deg, #10a37f, #1a7f64);
        --gradient-2: linear-gradient(135deg, #f29900, #ef4444);
        --gradient-3: linear-gradient(135deg, #19c37d, #212121);
    }

    /* Global Styles */
    .stApp {
        background-color: var(--bg-dark) !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* Main Header */
    .lumi-header {
        background: var(--gradient-1);
        padding: 1.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        text-align: center;
    }
    .lumi-header h1 {
        font-family: 'Outfit', sans-serif;
        font-size: 2.2rem;
        font-weight: 800;
        color: white;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .lumi-header p {
        color: rgba(255,255,255,0.85);
        font-size: 0.95rem;
        margin: 0.3rem 0 0 0;
    }

    /* Gemini Welcome Screen */
    .gemini-welcome {
        text-align: center;
        padding: 4rem 1rem 2.5rem 1rem;
    }
    .gemini-title {
        font-family: 'Outfit', sans-serif !important;
        font-size: 3.8rem !important;
        font-weight: 700 !important;
        background: linear-gradient(90deg, #4285f4, #9b72cb, #d96570, #4285f4);
        background-size: 200% auto;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        animation: shine 6s linear infinite;
        margin-bottom: 0.2rem !important;
        line-height: 1.2 !important;
    }
    .gemini-subtitle {
        font-family: 'Outfit', sans-serif !important;
        font-size: 2.2rem !important;
        font-weight: 500 !important;
        color: #444746 !important;
        margin-top: 0 !important;
    }
    @keyframes shine {
        to { background-position: 200% center; }
    }

    /* Suggestion Cards Grid */
    .suggestion-cards {
        margin-top: 1rem;
        margin-bottom: 3rem;
    }
    .suggestion-cards .stButton > button {
        height: 140px !important;
        background-color: var(--bg-card) !important;
        color: var(--text-primary) !important;
        border: 1px solid #3c4043 !important;
        border-radius: 16px !important;
        padding: 18px !important;
        text-align: left !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: flex-start !important;
        justify-content: flex-start !important;
        white-space: normal !important;
        word-wrap: break-word !important;
        font-size: 0.9rem !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: none !important;
    }
    .suggestion-cards .stButton > button:hover {
        background-color: var(--bg-card-hover) !important;
        border-color: #5f6368 !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3) !important;
        transform: translateY(-2px) !important;
    }

    /* Card Styles */
    .metric-card {
        background: var(--bg-card);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 14px;
        padding: 1.25rem;
        transition: all 0.3s ease;
        margin-bottom: 0.75rem;
    }
    .metric-card:hover {
        background: var(--bg-card-hover);
        border-color: rgba(255, 255, 255, 0.1);
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.25);
    }
    .metric-card .metric-icon {
        font-size: 1.8rem;
        margin-bottom: 0.5rem;
    }
    .metric-card .metric-value {
        font-family: 'Outfit', sans-serif;
        font-size: 1.8rem;
        font-weight: 700;
        color: var(--text-primary);
    }
    .metric-card .metric-label {
        color: var(--text-secondary);
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Chat Styles (ChatGPT Aesthetics) */
    .chat-message-user {
        background-color: #2f2f2f !important;
        border: 1px solid #3f3f46 !important;
        padding: 0.85rem 1.25rem;
        border-radius: 20px;
        margin: 0.75rem auto !important;
        color: var(--text-primary);
        max-width: 750px !important;
        font-size: 0.95rem;
        line-height: 1.5;
        box-shadow: 0 2px 6px rgba(0,0,0,0.15);
    }
    .chat-message-lumi {
        background: transparent !important;
        border: none !important;
        padding: 1.2rem 0;
        margin: 0.75rem auto !important;
        color: var(--text-primary);
        max-width: 750px !important;
        font-size: 0.95rem;
        line-height: 1.6;
        border-bottom: 1px solid #2d2f31;
    }
    .agent-badge {
        display: inline-flex !important;
        align-items: center;
        background: linear-gradient(90deg, #10a37f, #1a7f64) !important;
        color: white !important;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-bottom: 0.6rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Activity Feed */
    .trace-event {
        background: var(--bg-card);
        border-left: 3px solid var(--primary);
        padding: 0.6rem 1rem;
        margin: 0.3rem 0;
        border-radius: 0 8px 8px 0;
        font-size: 0.85rem;
        color: var(--text-secondary);
    }
    .trace-event.completed { border-left-color: var(--success); }
    .trace-event.error { border-left-color: var(--danger); }

    /* Achievement Badge */
    .achievement-badge {
        background: var(--bg-card);
        border: 1px solid rgba(245, 158, 11, 0.2);
        border-radius: 12px;
        padding: 0.75rem;
        text-align: center;
        transition: all 0.3s ease;
    }
    .achievement-badge:hover {
        border-color: rgba(245, 158, 11, 0.5);
        box-shadow: 0 4px 15px rgba(245, 158, 11, 0.15);
    }

    /* Streak Banner */
    .streak-banner {
        background: linear-gradient(135deg, #F59E0B22, #EF444422);
        border: 1px solid rgba(245, 158, 11, 0.2);
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
        margin: 0.5rem 0;
    }

    /* Hide Streamlit Defaults */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #171717 !important;
        border-right: 1px solid #2d2f31 !important;
    }
    [data-testid="stSidebar"] .stMarkdown h1 {
        font-family: 'Outfit', sans-serif;
        color: var(--text-primary);
    }

    /* Input Styling */
    .stTextInput > div > div > input {
        background: var(--bg-card) !important;
        border: 1px solid #3c4043 !important;
        color: var(--text-primary) !important;
        border-radius: 12px !important;
    }
    .stTextArea > div > div > textarea {
        background: var(--bg-card) !important;
        border: 1px solid #3c4043 !important;
        color: var(--text-primary) !important;
        border-radius: 12px !important;
    }

    /* Button Styling */
    .stButton > button {
        background: var(--gradient-1) !important;
        color: white !important;
        border: none !important;
        border-radius: 20px !important;
        padding: 0.5rem 1.5rem !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 15px rgba(66, 133, 244, 0.4) !important;
    }

    /* Circular Toggle Button Alignment (Plus/Close uploader) */
    .st-key-chat_plus_btn button {
        height: 44px !important;
        width: 44px !important;
        border-radius: 50% !important;
        margin-top: 4px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        background: #2f2f2f !important;
        border: 1px solid #3c4043 !important;
        color: var(--text-secondary) !important;
        font-size: 1.1rem !important;
    }
    .st-key-chat_plus_btn button:hover {
        background: #353740 !important;
        border-color: #5f6368 !important;
        color: var(--text-primary) !important;
    }

    /* Centering the columns row containing the chat plus button */
    div[data-testid="stHorizontalBlock"]:has(.st-key-chat_plus_btn) {
        max-width: 750px !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }

    /* File uploader dropdown container & items matching ChatGPT */
    .dropdown-wrapper {
        max-width: 750px;
        margin: 0 auto;
        display: flex;
        justify-content: flex-start;
    }
    .chatgpt-dropdown-menu {
        background-color: #2f2f2f !important;
        border: 1px solid #3f3f46 !important;
        border-radius: 14px !important;
        padding: 6px 0 !important;
        width: 320px !important;
        margin-left: 20px !important;
        margin-bottom: 8px !important;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3) !important;
    }
    .menu-item-uploader {
        width: 100% !important;
        display: block !important;
    }
    .menu-item-uploader [data-testid="stFileUploader"] {
        width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
        background-color: transparent !important;
        border: none !important;
    }
    .menu-item-uploader [data-testid="stFileUploader"] section {
        width: 100% !important;
        background-color: transparent !important;
        border: none !important;
        padding: 0 !important;
    }
    .menu-item-uploader [data-testid="stFileUploader"] section > input + div {
        display: none !important;
    }
    .menu-item-uploader [data-testid="stFileUploader"] button {
        background-color: transparent !important;
        color: transparent !important;
        border: none !important;
        width: 100% !important;
        height: 48px !important;
        text-align: left !important;
        padding: 12px 18px !important;
        border-radius: 0 !important;
        cursor: pointer !important;
        display: flex !important;
        align-items: center !important;
        position: relative !important;
        box-shadow: none !important;
    }
    .menu-item-uploader [data-testid="stFileUploader"] button:hover {
        background-color: #353740 !important;
    }
    .menu-item-uploader [data-testid="stFileUploader"] button::before {
        content: "📎   Add photos & files" !important;
        color: #ececf1 !important;
        position: absolute !important;
        left: 18px !important;
        font-size: 0.95rem !important;
        font-weight: 500 !important;
        font-family: 'Inter', sans-serif !important;
    }
    .chatgpt-menu-item {
        display: flex !important;
        align-items: center !important;
        gap: 12px !important;
        padding: 12px 18px !important;
        cursor: pointer !important;
        transition: background-color 0.2s ease !important;
    }
    .chatgpt-menu-item:hover {
        background-color: #353740 !important;
    }
    .chatgpt-menu-item .menu-icon {
        font-size: 1.1rem !important;
    }
    .chatgpt-menu-item .menu-text {
        font-size: 0.95rem !important;
        color: #ececf1 !important;
        font-weight: 500 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: space-between !important;
        width: 100% !important;
    }
    .chatgpt-menu-item .menu-text .badge {
        font-size: 0.7rem !important;
        background-color: #10a37f !important;
        color: white !important;
        padding: 2px 6px !important;
        border-radius: 8px !important;
        text-transform: uppercase !important;
        font-weight: 700 !important;
    }
    .disabled-menu-item {
        opacity: 0.65 !important;
    }

    /* Centering the clear attachment row */
    div[data-testid="stHorizontalBlock"]:has(.st-key-clear_attachment) {
        max-width: 750px !important;
        margin-left: auto !important;
        margin-right: auto !important;
        margin-bottom: 0.5rem !important;
    }

    /* Style the delete button specifically */
    .st-key-clear_attachment button {
        height: 32px !important;
        width: 32px !important;
        min-width: 32px !important;
        border-radius: 50% !important;
        margin-top: 12px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        background: #2f2f2f !important;
        border: 1px solid #3c4043 !important;
        color: #ef4444 !important;
        font-size: 0.8rem !important;
        padding: 0 !important;
    }
    .st-key-clear_attachment button:hover {
        background: #ef4444 !important;
        color: white !important;
        border-color: #ef4444 !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background: var(--bg-card);
        border-radius: 10px;
        color: var(--text-secondary);
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    .stTabs [aria-selected="true"] {
        background: var(--gradient-1) !important;
        color: white !important;
    }

    /* Progress Bar */
    .stProgress > div > div > div > div {
        background: var(--gradient-1) !important;
    }

    /* Selectbox */
    .stSelectbox > div > div {
        background: var(--bg-card) !important;
        border: 1px solid #3c4043 !important;
        border-radius: 10px !important;
    }
</style>
""", unsafe_allow_html=True)

# --- Session State Init ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "display_name" not in st.session_state:
    st.session_state.display_name = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "user_id" not in st.session_state:
    st.session_state.user_id = "default_user"
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "page" not in st.session_state:
    st.session_state.page = "💬 Chat with LUMI"
if "agent_traces" not in st.session_state:
    st.session_state.agent_traces = []
if "show_uploader" not in st.session_state:
    st.session_state.show_uploader = False
if "last_uploaded_file_name" not in st.session_state:
    st.session_state.last_uploaded_file_name = None
if "uploaded_file_path" not in st.session_state:
    st.session_state.uploaded_file_path = None
if "quiz_pdf_name" not in st.session_state:
    st.session_state.quiz_pdf_name = None
if "quiz_pdf_text" not in st.session_state:
    st.session_state.quiz_pdf_text = ""
if "generated_pdf_quiz" not in st.session_state:
    st.session_state.generated_pdf_quiz = ""
if "notes_pdf_name" not in st.session_state:
    st.session_state.notes_pdf_name = None
if "notes_pdf_text" not in st.session_state:
    st.session_state.notes_pdf_text = ""
if "generated_pdf_notes" not in st.session_state:
    st.session_state.generated_pdf_notes = ""


def api_call(endpoint, method="GET", data=None, files=None):
    """Make an API call to the LUMI backend."""
    try:
        url = f"{BACKEND_URL}{endpoint}"
        if method == "GET":
            resp = requests.get(url, params=data, timeout=180)
        elif method == "POST":
            if files:
                resp = requests.post(url, files=files, data=data, timeout=180)
            else:
                resp = requests.post(url, json=data, timeout=180)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {"error": f"Cannot connect to LUMI backend. Make sure the server is running at {BACKEND_URL}."}
    except Exception as e:
        return {"error": str(e)}


# --- Auto-login Check ---
if not st.session_state.logged_in:
    params = st.query_params
    if "user_id" in params:
        user_id = params["user_id"]
        # Fetch profile
        dashboard = api_call("/api/dashboard", data={"user_id": user_id})
        if "error" not in dashboard:
            st.session_state.user_id = user_id
            st.session_state.display_name = dashboard.get("student", {}).get("display_name", "Student")
            st.session_state.logged_in = True
            
            # Fetch history
            history = api_call("/api/history", data={"user_id": user_id})
            if "error" not in history:
                st.session_state.chat_history = history.get("messages", [])
            st.rerun()



# --- Daily Motivational Quotes inspired by real-life people ---
def get_daily_quote():
    quotes = [
        {
            "quote": "We must have perseverance and above all confidence in ourselves. We must believe that we are gifted for something and that this thing must be attained.",
            "author": "Marie Curie",
            "context": "Marie refined tons of pitchblende in a drafty, unheated shed for 4 years to discover Radium, paving the way for modern physics."
        },
        {
            "quote": "I have not failed. I've just found 10,000 ways that won't work.",
            "author": "Thomas Edison",
            "context": "Edison made thousands of unsuccessful attempts to find a durable filament for the lightbulb before succeeding, teaching us that learning is a process of elimination."
        },
        {
            "quote": "I have no special talents. I am only passionately curious.",
            "author": "Albert Einstein",
            "context": "Einstein's constant curiosity about the universe led to the theory of relativity, showing that questioning is the key to deep understanding."
        },
        {
            "quote": "However difficult life may seem, there is always something you can do and succeed at.",
            "author": "Stephen Hawking",
            "context": "Diagnosed with ALS at 21, Hawking overcame motor neuron disease to publish groundbreaking work in cosmology, proving that limitations are only physical."
        },
        {
            "quote": "Like what you do, and then you will do your best.",
            "author": "Katherine Johnson",
            "context": "Katherine overcame intense gender and racial barriers at NASA, manually calculating trajectories that sent Apollo 11 astronauts to the Moon."
        },
        {
            "quote": "If you want to master something, teach it. The more you explain, the more you learn.",
            "author": "Richard Feynman",
            "context": "Feynman believed in simple explanations. He won the Nobel Prize in Physics, but was most famous for his engaging lectures, creating the Feynman Technique."
        },
        {
            "quote": "It always seems impossible until it's done.",
            "author": "Nelson Mandela",
            "context": "Mandela spent 27 years in prison before leading a peaceful transition to democracy in South Africa, demonstrating the power of resilience."
        }
    ]
    import datetime
    day = datetime.datetime.now().weekday()
    return quotes[day % len(quotes)]


# --- Login Page ---
if not st.session_state.logged_in:
    # Use layout columns to center the authentication card
    col1, col2, col3 = st.columns([1.2, 1.6, 1.2])
    
    with col2:
        st.markdown("""
        <div style="background-color: #1e1f20; border: 1px solid #3c4043; border-radius: 24px; padding: 2.5rem; text-align: center; box-shadow: 0 10px 30px rgba(0,0,0,0.5); margin-top: 12vh; margin-bottom: 1.5rem;">
            <div style="font-size: 3.5rem; margin-bottom: 0.5rem; filter: drop-shadow(0 2px 8px rgba(66, 133, 244, 0.3));">🌟</div>
            <h1 style="font-family: 'Outfit', sans-serif; font-size: 2.4rem; background: linear-gradient(90deg, #4285f4, #9b72cb, #d96570); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.2rem; font-weight: 700; letter-spacing: -0.5px;">LUMI</h1>
            <p style="color: #c4c7c5; font-size: 0.9rem; margin-bottom: 0;">Your AI Study Bestie</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Text input for Name
        name = st.text_input("Name 👤", placeholder="Enter your name here")
        
        st.markdown("<div style='margin-bottom: 0.75rem;'></div>", unsafe_allow_html=True)
        
        # Google sign-in button
        if st.button("🔑 Sign in with Google", use_container_width=True):
            if not name.strip():
                st.warning("Please enter your name to sign in!")
            else:
                user_id = name.strip().lower().replace(" ", "_")
                st.session_state.user_id = user_id
                st.session_state.display_name = name.strip()
                # Register user with backend (this updates the name in the DB)
                api_call("/api/dashboard", data={"user_id": user_id, "display_name": name.strip()})
                st.session_state.logged_in = True
                
                # Fetch history
                history = api_call("/api/history", data={"user_id": user_id})
                if "error" not in history:
                    st.session_state.chat_history = history.get("messages", [])
                
                # Set query param for sticky login
                st.query_params["user_id"] = user_id
                st.rerun()
    st.stop()


# --- Sidebar ---
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <h1 style="font-family: 'Outfit', sans-serif; font-size: 2rem; background: linear-gradient(135deg, #7C3AED, #06B6D4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0;">🌟 LUMI</h1>
        <p style="color: #94A3B8; font-size: 0.75rem; margin-top: 0;">Your AI Study Bestie</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Navigation
    page = st.radio(
        "Navigation",
        ["💬 Chat with LUMI", "📝 Quiz", "📋 Notes", "🧘 Wellness", "⚙️ Settings"],
        label_visibility="collapsed",
    )
    st.session_state.page = page

    st.divider()

    # Quick Stats
    dashboard = api_call("/api/dashboard", data={"user_id": st.session_state.user_id})
    if "error" not in dashboard:
        student = dashboard.get("student", {})

        st.markdown(f"""
        <div class="streak-banner">
            <div style="font-size: 1.5rem;">🔥</div>
            <div style="font-size: 1.4rem; font-weight: 700; color: #F59E0B;">{student.get('study_streak', 0)} Day Streak</div>
            <div style="font-size: 0.75rem; color: #94A3B8;">Keep it going!</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="metric-card" style="margin-top: 0.5rem;">
            <div class="metric-label">⭐ XP Points</div>
            <div class="metric-value" style="font-size: 1.3rem;">{student.get('xp_points', 0)}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">📝 Quizzes Taken</div>
            <div class="metric-value" style="font-size: 1.3rem;">{student.get('total_quizzes', 0)}</div>
        </div>
        """, unsafe_allow_html=True)

    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.chat_history = []
        st.session_state.user_id = "default_user"
        st.session_state.display_name = None
        st.session_state.session_id = None
        st.query_params.clear()
        st.rerun()

    st.divider()
    st.markdown(f"<p style='color: #475569; font-size: 0.7rem; text-align: center;'>LUMI v{LUMI_VERSION}<br>Powered by Google ADK + Gemini</p>", unsafe_allow_html=True)


# ===== PAGES =====

# --- CHAT ---
if "Chat" in st.session_state.page:
    # Fetch student profile for personalized Gemini greeting
    dashboard = api_call("/api/dashboard", data={"user_id": st.session_state.user_id})
    student = dashboard.get("student", {}) if "error" not in dashboard else {}

    # 1. Daily Motivational Quote Banner
    q = get_daily_quote()
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1e1f20, #282a2c); border-left: 4px solid var(--primary-light); border-radius: 12px; padding: 1.2rem; margin-bottom: 1.5rem; box-shadow: 0 4px 15px rgba(0,0,0,0.15);">
        <p style="font-style: italic; color: #e3e3e3; font-size: 1.05rem; margin-bottom: 0.5rem; font-family: 'Inter', sans-serif;">"{q['quote']}"</p>
        <p style="color: var(--primary-light); font-weight: 700; font-size: 0.85rem; margin-bottom: 0.5rem; text-transform: uppercase;">— {q['author']}</p>
        <p style="color: #94a3b8; font-size: 0.8rem; margin: 0; line-height: 1.4;">💡 <strong>Real-Life Context:</strong> {q['context']}</p>
    </div>
    """, unsafe_allow_html=True)

    # Conditional welcome header (only shown if chat history is empty)
    if len(st.session_state.chat_history) == 0:
        st.markdown(f"""
        <div class="gemini-welcome" style="padding-top: 1.5rem;">
            <h1 class="gemini-title">Hello, {student.get('display_name', 'Student')}.</h1>
            <h2 class="gemini-subtitle">How can I help you learn today?</h2>
        </div>
        """, unsafe_allow_html=True)

        # Suggestion Cards Grid (Gemini Style)
        st.markdown('<div class="suggestion-cards">', unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            if st.button("📝\n\n**Quiz me**\nGenerate a practice quiz on your current topics", key="sc_quiz"):
                st.session_state.quick_action = "Give me a quiz on a topic I'm studying"
        with col2:
            if st.button("📋\n\n**Make notes**\nCreate summary notes and flashcards", key="sc_notes"):
                st.session_state.quick_action = "Create summary notes for my current topic"
        with col3:
            if st.button("📅\n\n**Plan study**\nOrganize an exam preparation schedule", key="sc_plan"):
                st.session_state.quick_action = "Help me create a study plan for my upcoming exams"
        with col4:
            if st.button("🧘\n\n**Wellness check**\nLog health metrics and prevent burnout", key="sc_wellness"):
                st.session_state.quick_action = "Help me log my wellness stats and check my stress levels"
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        # Minimal header if chat has started
        st.markdown("""
        <div style="padding: 0.5rem 0; border-bottom: 1px solid #2d2f31; margin-bottom: 1rem; display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 1.5rem;">🌟</span>
            <span style="font-weight: 700; color: #e3e3e3; font-size: 1.15rem; font-family: 'Outfit', sans-serif;">LUMI Chat</span>
        </div>
        """, unsafe_allow_html=True)

    # Chat Display
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(f'<div class="chat-message-user">{msg["content"]}</div>', unsafe_allow_html=True)
            else:
                agent = msg.get("agent", "lumi_orchestrator")
                agent_display = agent.replace("_", " ").title()
                st.markdown(f"""
                <div class="chat-message-lumi">
                    <div class="agent-badge">🤖 {agent_display}</div>
                    <div>{msg["content"]}</div>
                </div>
                """, unsafe_allow_html=True)

    # Relocated File Uploader Box styled as a ChatGPT Dropdown menu (visible when toggled open)
    if st.session_state.show_uploader:
        st.markdown('<div class="dropdown-wrapper"><div class="chatgpt-dropdown-menu"><div class="menu-item-uploader">', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "",
            type=["pdf", "png", "jpg", "jpeg", "txt", "md"],
            help="Upload notes or study material for LUMI to analyze",
            key="chat_file_uploader",
            label_visibility="collapsed"
        )
        if uploaded_file:
            # Upload file if it's new
            if st.session_state.last_uploaded_file_name != uploaded_file.name:
                with st.spinner("Analyzing document..."):
                    resp = api_call(
                        f"/api/upload?user_id={st.session_state.user_id}",
                        method="POST",
                        files={"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)},
                    )
                    if "error" not in resp and resp.get("status") == "success":
                        st.session_state.last_uploaded_file_name = uploaded_file.name
                        st.session_state.uploaded_file_path = resp.get("file_path", "")
                        st.session_state.uploaded_text = resp.get("extracted_text", "")
                        st.session_state.show_uploader = False
                        st.rerun()
                    else:
                        st.error(f"❌ {resp.get('error', resp.get('detail', 'Upload failed'))}")
        
        st.markdown("""
            </div>
            <div class="chatgpt-menu-item disabled-menu-item">
                <span class="menu-icon">🎨</span>
                <span class="menu-text">Create image <span class="badge">PRO</span></span>
            </div>
            <div class="chatgpt-menu-item disabled-menu-item">
                <span class="menu-icon">🌐</span>
                <span class="menu-text">Web search</span>
            </div>
            <div class="chatgpt-menu-item disabled-menu-item">
                <span class="menu-icon">🔎</span>
                <span class="menu-text">Deep research</span>
            </div>
        </div></div>
        """, unsafe_allow_html=True)

    # Attachment Preview Chip (displays when a file is attached)
    if st.session_state.last_uploaded_file_name:
        chip_col1, chip_col2 = st.columns([10, 1])
        with chip_col1:
            st.markdown(f"""
            <div style="background-color: #2f2f2f; border: 1px solid #3f3f46; border-radius: 12px; padding: 8px 12px; display: flex; align-items: center; gap: 8px; margin-top: 10px;">
                <span style="font-size: 1.1rem; color: #10a37f;">📎</span>
                <span style="font-size: 0.85rem; font-weight: 500; color: #ececf1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                    {st.session_state.last_uploaded_file_name}
                </span>
            </div>
            """, unsafe_allow_html=True)
        with chip_col2:
            if st.button("✖", key="clear_attachment", help="Remove attachment"):
                st.session_state.last_uploaded_file_name = None
                st.session_state.uploaded_file_path = None
                st.session_state.uploaded_text = ""
                st.rerun()

    # Bottom Chat Controls & Input
    controls_col, input_col = st.columns([1, 12])
    with controls_col:
        # Chat uploader toggle button
        plus_btn_label = "➕"
        if st.session_state.show_uploader:
            plus_btn_label = "✖️"
        
        if st.button(plus_btn_label, help="Attach study materials (PDF, images, etc.)", use_container_width=True, key="chat_plus_btn"):
            st.session_state.show_uploader = not st.session_state.show_uploader
            st.rerun()

    with input_col:
        # Show small active file indicator if a file is uploaded
        active_file_info = ""
        if st.session_state.last_uploaded_file_name:
            active_file_info = f" (📎 Attached: {st.session_state.last_uploaded_file_name})"
        
        user_input = st.chat_input(f"Ask LUMI anything...{active_file_info} 💬", key="chat_input")

    # Quick actions check
    quick = st.session_state.pop("quick_action", None)
    if quick:
        user_input = quick

    if user_input:
        # Get file to attach
        file_path_to_send = None
        uploaded_filename = st.session_state.last_uploaded_file_name
        if uploaded_filename and hasattr(st.session_state, "uploaded_file_path") and st.session_state.uploaded_file_path:
            file_path_to_send = st.session_state.uploaded_file_path
        
        # Reset attachment/uploader state for subsequent queries
        st.session_state.show_uploader = False
        st.session_state.last_uploaded_file_name = None
        st.session_state.uploaded_file_path = None
        st.session_state.uploaded_text = ""

        # Build message with attachment badge in chat history
        display_message = user_input
        if uploaded_filename:
            display_message = f"📎 **Uploaded: {uploaded_filename}**\n\n{user_input}"

        st.session_state.chat_history.append({"role": "user", "content": display_message})

        # Call API
        with st.spinner("🌟 LUMI is thinking..."):
            response = api_call("/api/chat", method="POST", data={
                "message": user_input,
                "user_id": st.session_state.user_id,
                "session_id": st.session_state.session_id,
                "file_path": file_path_to_send,
            })

        if "error" in response:
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": f"⚠️ {response['error']}",
                "agent": "system",
            })
        else:
            st.session_state.session_id = response.get("session_id", st.session_state.session_id)
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response.get("response", "No response"),
                "agent": response.get("agent_used", "lumi_orchestrator"),
            })
            # Store traces
            if response.get("traces"):
                st.session_state.agent_traces.extend(response["traces"])

        st.rerun()


# --- QUIZ PAGE ---
elif "Quiz" in st.session_state.page:
    st.markdown("""
    <div class="lumi-header">
        <h1>📝 Practice Quiz</h1>
        <p>Upload a document and test your comprehension immediately</p>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_quiz_pdf = st.file_uploader(
        "Upload a PDF to generate a quiz from it",
        type=["pdf"],
        key="quiz_pdf_page_uploader"
    )
    
    difficulty = st.select_slider("Difficulty", options=["easy", "medium", "hard"], value="medium", key="quiz_page_diff")
    num_questions = st.number_input("Number of Questions", min_value=1, max_value=50, value=5, step=1, key="quiz_page_num")
    
    if uploaded_quiz_pdf:
        if st.session_state.quiz_pdf_name != uploaded_quiz_pdf.name:
            with st.spinner("Extracting text from PDF..."):
                resp = api_call(
                    f"/api/upload?user_id={st.session_state.user_id}",
                    method="POST",
                    files={"file": (uploaded_quiz_pdf.name, uploaded_quiz_pdf.getvalue(), uploaded_quiz_pdf.type)},
                )
                if "error" not in resp and resp.get("status") == "success":
                    st.session_state.quiz_pdf_name = uploaded_quiz_pdf.name
                    st.session_state.quiz_pdf_text = resp.get("extracted_text", "")
                    st.success("✅ PDF processed successfully!")
                else:
                    st.error(f"❌ Upload failed: {resp.get('error', 'unknown error')}")
        
        if st.session_state.quiz_pdf_text:
            if st.button("🚀 Generate Quiz from PDF", use_container_width=True, key="quiz_page_btn"):
                with st.spinner("🧠 Generating quiz..."):
                    prompt_msg = f"Generate a {difficulty} mcq quiz with {num_questions} questions based on this text:\n\n{st.session_state.quiz_pdf_text[:4000]}"
                    resp = api_call("/api/chat", method="POST", data={
                        "message": prompt_msg,
                        "user_id": st.session_state.user_id,
                        "session_id": st.session_state.session_id,
                    })
                    if "error" not in resp:
                        st.session_state.session_id = resp.get("session_id")
                        st.session_state.generated_pdf_quiz = resp.get("response", "")
                    else:
                        st.error(resp["error"])
    
    if st.session_state.generated_pdf_quiz:
        st.markdown("---")
        st.markdown("### 📝 Your Practice Quiz")
        try:
            import re
            raw_quiz = st.session_state.generated_pdf_quiz.strip()
            
            # Strategy 1: Extract JSON from markdown code block (```json ... ```)
            code_block_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', raw_quiz, re.DOTALL)
            if code_block_match:
                raw_quiz = code_block_match.group(1).strip()
            
            # Strategy 2: Extract the first JSON object { ... } from the text
            if not raw_quiz.startswith("{"):
                json_match = re.search(r'(\{.*\})', raw_quiz, re.DOTALL)
                if json_match:
                    raw_quiz = json_match.group(1).strip()
            
            # Parse the extracted JSON
            quiz_data = json.loads(raw_quiz)
            
            st.subheader(quiz_data.get("quiz_title", "Practice Quiz"))
            st.caption(f"**Subject:** {quiz_data.get('subject', 'General')} | **Difficulty:** {quiz_data.get('difficulty', 'medium').upper()}")
            
            # Render interactive form for quiz
            with st.form("interactive_quiz_form"):
                user_answers = {}
                for idx, q in enumerate(quiz_data.get("questions", [])):
                    st.markdown(f"**Question {idx + 1}:** {q.get('question')}")
                    options = q.get("options", [])
                    user_answers[q.get("id")] = st.radio(
                        "Choose the best option:",
                        options=options,
                        key=f"quiz_q_{q.get('id')}",
                        index=None
                    )
                    st.write("---")
                
                submitted = st.form_submit_button("Submit Quiz Answers", use_container_width=True)
                
                if submitted:
                    correct_count = 0
                    total_questions = len(quiz_data.get("questions", []))
                    
                    for idx, q in enumerate(quiz_data.get("questions", [])):
                        selected = user_answers.get(q.get("id"))
                        correct_option_letter = str(q.get("correct_answer")).strip().upper()
                        options = q.get("options", [])
                        
                        st.markdown(f"**Q{idx + 1}: {q.get('question')}**")
                        
                        # Parse selected answer letter robustly
                        selected_letter = ""
                        if selected:
                            if ")" in selected:
                                selected_letter = selected.split(")")[0].strip().upper()
                            else:
                                try:
                                    opt_idx = options.index(selected)
                                    selected_letter = chr(65 + opt_idx) # 'A', 'B', etc.
                                except ValueError:
                                    selected_letter = selected.strip().upper()
                        
                        if selected_letter == correct_option_letter:
                            st.success(f"✅ **Correct!** You selected: {selected}")
                            correct_count += 1
                        else:
                            st.error(f"❌ **Incorrect.** You selected: {selected or 'None'}. Correct answer: {correct_option_letter}")
                            
                        st.info(f"💡 **Explanation:** {q.get('explanation')}")
                        st.write("---")
                    
                    score_percentage = int((correct_count / total_questions) * 100) if total_questions > 0 else 0
                    st.metric(label="Your Score", value=f"{correct_count} / {total_questions}", delta=f"{score_percentage}%")
                    
                    # Persist quiz result to database
                    submit_resp = api_call("/api/quiz/submit", method="POST", data={
                        "quiz_data": json.dumps(quiz_data),
                        "answers": {str(k): (v or "") for k, v in user_answers.items()},
                        "user_id": st.session_state.user_id,
                        "subject": quiz_data.get("subject", ""),
                        "topic": quiz_data.get("topic", ""),
                        "difficulty": quiz_data.get("difficulty", "medium"),
                    })
                    if submit_resp.get("status") == "success":
                        st.success(f"🎉 {submit_resp.get('message', 'Quiz saved!')}")
                    
                    
        except Exception as e:
            # Fallback to standard markdown if the response was not JSON formatted
            st.markdown(st.session_state.generated_pdf_quiz)



# --- NOTES PAGE ---
elif "Notes" in st.session_state.page:
    st.markdown("""
    <div class="lumi-header">
        <h1>📋 Short Notes Creator</h1>
        <p>Upload a document to generate structured, summary notes</p>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_notes_pdf = st.file_uploader(
        "Upload a PDF to generate concise study notes",
        type=["pdf"],
        key="notes_pdf_page_uploader"
    )
    
    note_style = st.selectbox("Notes Style", ["bullet_points", "cornell_notes", "mind_map_summary"], key="note_style_page_pdf")
    
    if uploaded_notes_pdf:
        if st.session_state.notes_pdf_name != uploaded_notes_pdf.name:
            with st.spinner("Extracting text from PDF..."):
                resp = api_call(
                    f"/api/upload?user_id={st.session_state.user_id}",
                    method="POST",
                    files={"file": (uploaded_notes_pdf.name, uploaded_notes_pdf.getvalue(), uploaded_notes_pdf.type)},
                )
                if "error" not in resp and resp.get("status") == "success":
                    st.session_state.notes_pdf_name = uploaded_notes_pdf.name
                    st.session_state.notes_pdf_text = resp.get("extracted_text", "")
                    st.success("✅ PDF processed successfully!")
                else:
                    st.error(f"❌ Upload failed: {resp.get('error', 'unknown error')}")
        
        if st.session_state.notes_pdf_text:
            if st.button("📋 Generate Short Notes", use_container_width=True, key="notes_page_btn"):
                with st.spinner("🧠 Generating notes..."):
                    prompt_msg = f"Create concise short notes in {note_style} style based on this text:\n\n{st.session_state.notes_pdf_text[:4000]}"
                    resp = api_call("/api/chat", method="POST", data={
                        "message": prompt_msg,
                        "user_id": st.session_state.user_id,
                        "session_id": st.session_state.session_id,
                    })
                    if "error" not in resp:
                        st.session_state.session_id = resp.get("session_id")
                        st.session_state.generated_pdf_notes = resp.get("response", "")
                    else:
                        st.error(resp["error"])
    
    if st.session_state.generated_pdf_notes:
        st.markdown("---")
        st.markdown("### 📋 Your Short Notes")
        st.markdown(st.session_state.generated_pdf_notes)


# --- WELLNESS PAGE ---
elif "Wellness" in st.session_state.page:
    st.markdown("""
    <div class="lumi-header">
        <h1>🧘 Wellness Center</h1>
        <p>Log health stats, prevent burnout, and analyze sleep/diet tips</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 😴 Log Daily Wellness")
        sleep_hours = st.slider("Sleep hours last night", 0.0, 12.0, 7.0, 0.5, key="well_page_sleep")
        study_hours = st.slider("Study hours today", 0.0, 16.0, 3.0, 0.5, key="well_page_study")
        breaks_taken = st.number_input("Breaks taken today", 0, 20, 2, key="well_page_breaks")
        water_glasses = st.number_input("Glasses of water drank", 0, 20, 4, key="well_page_water")
        mood_val = st.select_slider("Current mood", options=["😫 Stressed", "😔 Tired", "😐 Neutral", "🙂 Good", "😊 Great"], key="well_page_mood")
        
        mood_mapping = {"😫 Stressed": "stressed", "😔 Tired": "tired", "😐 Neutral": "neutral", "🙂 Good": "good", "😊 Great": "great"}
        
        if st.button("💾 Save Stats", use_container_width=True, key="well_page_btn"):
            resp = api_call("/api/wellness", method="POST", data={
                "user_id": st.session_state.user_id,
                "sleep_hours": sleep_hours,
                "study_hours": study_hours,
                "breaks_taken": breaks_taken,
                "water_glasses": water_glasses,
                "mood": mood_mapping.get(mood_val, "neutral"),
            })
            if "error" not in resp:
                st.success("✅ Wellness data logged!")
            else:
                st.error(resp["error"])
                
    with col2:
        st.markdown("### 🥗 Sleep & Diet Analyzer")
        if sleep_hours < 6:
            st.warning("😴 **Sleep Alert:** You slept less than 6 hours. This negatively impacts focus and memory. Try to get 7-8 hours tonight.")
        else:
            st.success("✅ **Sleep Status:** Good sleep! Aim to maintain this pattern for consistency.")
            
        if study_hours > 6:
            st.warning("⚠️ **Burnout Risk:** Studying over 6 hours straight increases fatigue. Take a 10-minute stretch break every hour.")
        
        if water_glasses < 6:
            st.info("💧 **Hydration Tip:** Drink at least 2 more glasses of water to stay alert and avoid study headaches.")
        
        st.markdown("""
        **🧠 Brain Food Recommendations:**
        - **Blueberries & Nuts:** Boost cognitive function.
        - **Green Tea:** Steady, focused energy without caffeine crashes.
        - **Leafy Greens:** Contain antioxidants that protect brain health.
        """)


# --- SETTINGS ---
elif "Settings" in st.session_state.page:
    st.markdown("""
    <div class="lumi-header">
        <h1>⚙️ Settings</h1>
        <p>Customize your LUMI experience</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 👤 Profile")
        user_id = st.text_input("User ID", value=st.session_state.user_id)
        if user_id != st.session_state.user_id:
            st.session_state.user_id = user_id

        st.markdown("### 📚 Subjects")
        subjects = st.text_input("Your subjects (comma-separated)", placeholder="Math, Physics, Chemistry")
        if subjects:
            st.info(f"Subjects: {subjects}")

        st.markdown("### 🎯 Learning Style")
        style = st.selectbox("Preferred learning style", ["balanced", "visual", "reading", "practice"])

    with col2:
        st.markdown("### 🔒 Privacy & Security")
        st.markdown("""
        LUMI takes your privacy seriously:
        - ✅ PII detection & masking
        - ✅ Input validation & sanitization
        - ✅ Prompt injection protection
        - ✅ Secure file upload validation
        - ✅ Consent-based data storage
        """)

        consent = st.checkbox("I consent to LUMI storing my study data for personalization", value=True)
        if st.button("🗑️ Clear Chat History"):
            st.session_state.chat_history = []
            st.success("Chat history cleared!")

        st.markdown("### 🔗 Backend")
        st.code(f"Backend URL: {BACKEND_URL}")
        health = api_call("/health")
        if "error" not in health:
            st.success(f"✅ Backend: {health.get('status', 'unknown')} (v{health.get('version', '?')})")
        else:
            st.error(f"❌ Backend unreachable: {health.get('error', 'Unknown error')}")

    # Audit Logs
    st.divider()
    st.markdown("### 📋 Security Audit Logs")
    audit = api_call("/api/audit", data={"limit": 20})
    if "error" not in audit:
        logs = audit.get("logs", [])
        if logs:
            for log in logs[:10]:
                severity_icon = "🔵" if log["severity"] == "info" else "🟡" if log["severity"] == "warning" else "🔴"
                st.markdown(f"""
                <div class="trace-event">
                    {severity_icon} <strong>{log['event_type']}</strong>
                    <span style="float: right; font-size: 0.7rem;">{log.get('timestamp', '')[:19]}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No audit logs yet.")
