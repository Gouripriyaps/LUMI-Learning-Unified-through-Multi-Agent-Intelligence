# 🚀 LUMI Deployment Guide

## Local Development

### Prerequisites
- Python 3.11+
- Google AI Studio API Key

### Step-by-Step Setup

```bash
# 1. Clone repository
git clone https://github.com/yourusername/LUMI.git
cd LUMI

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your GOOGLE_API_KEY

# 5. Start backend (Terminal 1)
uvicorn backend.main:app --reload --port 8000

# 6. Start frontend (Terminal 2)
streamlit run frontend/streamlit_app.py --server.port 8501
```

---

## Docker Deployment

### Build & Run

```bash
# Build and start all services
docker-compose up --build

# Run in background
docker-compose up --build -d

# Check logs
docker-compose logs -f

# Stop
docker-compose down
```

### Services
| Service | Port | URL |
|---------|------|-----|
| Backend (FastAPI) | 8009 | http://localhost:8009 |
| Frontend (Streamlit) | 8501 | http://localhost:8501 |
| API Docs | 8009 | http://localhost:8009/docs |

---

## Google Cloud Run Deployment

### Prerequisites
- Google Cloud account with billing enabled
- `gcloud` CLI installed
- Docker installed

### Steps

```bash
# 1. Authenticate
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# 2. Enable APIs
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com

# 3. Build container
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/lumi

# 4. Deploy
gcloud run deploy lumi \
  --image gcr.io/YOUR_PROJECT_ID/lumi \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8000 \
  --set-env-vars GOOGLE_API_KEY=your_key_here \
  --memory 1Gi \
  --cpu 1
```

---

## Render Deployment

### Steps
1. Push code to GitHub
2. Connect repository to Render
3. Create a new Web Service
4. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - **Environment Variables**: Add `GOOGLE_API_KEY`

---

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GOOGLE_API_KEY` | ✅ Yes | — | Google AI Studio API key |
| `GEMINI_MODEL` | No | `gemini-2.5-flash` | LLM model |
| `DATABASE_URL` | No | `sqlite+aiosqlite:///./lumi.db` | Database URL |
| `LOG_LEVEL` | No | `INFO` | Log verbosity |
| `BACKEND_HOST` | No | `0.0.0.0` | Backend host |
| `BACKEND_PORT` | No | `8000` | Backend port |
| `MAX_INPUT_LENGTH` | No | `10000` | Max input chars |
| `MAX_FILE_SIZE_MB` | No | `10` | Max upload MB |
