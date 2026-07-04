<<<<<<< HEAD
# 🌟 LUMI — Learning Unified through Multi-agent Intelligence

### Your AI Study Bestie for Learning, Wellness, and Exam Success

> Built for the **Kaggle "AI Agents: Intensive Vibe Coding Capstone Project"** | **Track: Concierge Agents**

---

## 🎯 Problem Statement

Students struggle because learning success depends on far more than studying alone — it requires concept understanding, doubt clearing, time management, revision planning, note-taking, practice testing, sleep quality, nutrition, motivation, and consistency. Most apps solve only one piece.

**LUMI** acts as a personalized AI study companion that coordinates **10 specialized agents** to support the entire learning journey — from explaining concepts to generating quizzes, from creating study plans to monitoring wellness.

---

## 🏗️ Architecture

```
Student → Streamlit UI → FastAPI Backend → LUMI Orchestrator Agent
                                                    ↓
                                            10 Specialized Sub-Agents
                                                    ↓
                                        4 MCP Servers + 6 Skills
                                                    ↓
                                     SQLite Database + Session Memory
```

### Multi-Agent System (Google ADK)

| Agent | Role | Tools |
|-------|------|-------|
| 📚 **Study Agent** | Explains concepts, teaches topics | Summary, YouTube |
| 🔍 **Doubt Solver Agent** | Answers questions, analyzes documents | — |
| 📅 **Planner Agent** | Creates study schedules and plans | Study Planning |
| 📝 **Quiz Agent** | Generates quizzes with adaptive difficulty | Quiz Generation |
| 📋 **Notes Agent** | Creates summaries, flashcards, formulas | Summary, Flashcard |
| 🎬 **Learning Resource Agent** | Recommends YouTube & resources | Recommendations |
| 📊 **Progress Agent** | Tracks progress and analytics | Progress Analysis |
| 🧘 **Wellness Agent** | Monitors health, prevents burnout | — |
| 🥗 **Nutrition Agent** | Study-friendly nutrition guidance | — |
| 💪 **Motivation Agent** | Personalized encouragement | — |

### MCP Servers (FastMCP)

| Server | Purpose |
|--------|---------|
| 📦 Educational Resource | Subject syllabi, topic prerequisites |
| 🎬 YouTube Resource | Educational video recommendations |
| 📅 Calendar | Exam scheduling, timetable generation |
| 📄 Document | PDF parsing, text extraction |

---

## ✅ Kaggle Criteria Mapping

| # | Criterion | Implementation |
|---|-----------|---------------|
| 1 | **Multi-Agent System** | Orchestrator + 10 LlmAgent sub-agents via Google ADK |
| 2 | **MCP Integration** | 4 FastMCP servers connected via MCPToolset |
| 3 | **Agent Skills** | 6 modular, reusable tool functions |
| 4 | **Memory & Context** | ADK session state + SQLite persistence |
| 5 | **Security** | PII detection, injection protection, consent, audit |
| 6 | **Deployability** | Docker, docker-compose, Cloud Run ready |
| 7 | **Observability** | Agent tracing, structured logging, audit logs, WebSocket feed |
| 8 | **Production-Ready** | FastAPI, Pydantic validation, error handling, docs |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Google AI Studio API Key ([get one here](https://aistudio.google.com/apikey))

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/LUMI.git
cd LUMI

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

### Run

```bash
# Terminal 1: Start the backend
uvicorn backend.main:app --reload --port 8000

# Terminal 2: Start the frontend
streamlit run frontend/streamlit_app.py --server.port 8501
```

Open **http://localhost:8501** in your browser.

### Docker

```bash
docker-compose up --build
```

---

## 📁 Project Structure

```
LUMI/
├── backend/
│   ├── agents/           # 10 specialized agents + orchestrator
│   ├── skills/           # 6 reusable skill modules
│   ├── mcp_servers/      # 4 MCP servers
│   ├── security/         # Guardrails, PII, validation, consent
│   ├── memory/           # Session management, student profiles
│   ├── observability/    # Logging, tracing, audit
│   ├── database/         # SQLAlchemy models, migrations
│   ├── api/              # FastAPI routes, WebSocket, schemas
│   └── main.py           # Application entry point
├── frontend/
│   └── streamlit_app.py  # Streamlit dashboard UI
├── tests/                # Test suite
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🔒 Security Features

- **Input Validation**: Max length, character encoding, sanitization
- **Prompt Injection Protection**: 12+ injection patterns detected and blocked
- **PII Detection & Masking**: Emails, phones, student IDs, addresses, SSNs
- **Secure File Upload**: Extension whitelist, size limits, magic byte verification
- **Consent Management**: Opt-in data storage with revocation support
- **Audit Logging**: All security events recorded with timestamps

---

## 📡 Observability

- **Agent Tracing**: Every agent activation recorded with duration
- **Tool Call Logging**: All tool invocations logged with parameters
- **Real-time Activity Feed**: WebSocket-powered agent activity in the UI
- **Structured Logging**: JSON-formatted logs with session correlation
- **Audit Trail**: Security events persisted to database

---

## 🎮 Gamification

- 🔥 Study streaks with milestone badges
- ⭐ XP points and level progression
- 🏆 Achievement badges (First Quiz, Quiz Champion, etc.)
- 📊 Progress tracking with visual analytics

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| AI Framework | Google ADK (Agent Development Kit) |
| LLM | Gemini 2.5 Flash |
| MCP | FastMCP |
| Backend | FastAPI + Uvicorn |
| Frontend | Streamlit |
| Database | SQLite + SQLAlchemy (async) |
| Deployment | Docker, Cloud Run |
| Security | Custom guardrails + ADK callbacks |

---

## 📋 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_API_KEY` | Google AI Studio API key | Required |
| `GEMINI_MODEL` | Gemini model name | `gemini-2.5-flash` |
| `DATABASE_URL` | Database connection string | `sqlite+aiosqlite:///./lumi.db` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `MAX_INPUT_LENGTH` | Max user input chars | `10000` |
| `MAX_FILE_SIZE_MB` | Max upload file size | `10` |

---

## 🧪 Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ -v --cov=backend
```

---

## 📄 License

This project is built for the Kaggle AI Agents Capstone competition.

---

## 🙏 Acknowledgments

- [Google ADK](https://github.com/google/adk-python) — Multi-agent framework
- [FastMCP](https://github.com/jlowin/fastmcp) — MCP server framework
- [Streamlit](https://streamlit.io) — Frontend framework
- [Google Gemini](https://ai.google.dev) — LLM backbone
=======
# LUMI-Learning-Unified-through-Multi-Agent-Intelligence
LUMI (Learning Unified through Multi-Agent Intelligence) is an AI-powered study companion built with Google ADK and Gemini 2.5 Flash that combines personalized learning, study planning, progress tracking, wellness support, and gamification to help students achieve their academic goals.
>>>>>>> dc9ed93edecd9085cf735401d37ea4c600dc03ce
