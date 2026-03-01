# Candidate Fit

An AI-powered resume evaluation tool that scores a candidate across 10 dimensions against a job description — giving recruiters and hiring managers a structured, data-driven picture of fit in seconds.

Upload a JD and a resume, hit evaluate, and get back detailed scores, reasoning, strengths, and concerns for every category. No vibes, just signal.

**Live demo:**
- Frontend: https://candidate-fit-frontend.onrender.com
- Backend API: https://candidate-fit-backend.onrender.com

---

## What It Does

The app runs 10 parallel LLM evaluations, each focused on a specific dimension of candidate fit:

| # | Category | What it looks at |
|---|----------|-----------------|
| 1 | Skills Match | Technical skills coverage and proficiency |
| 2 | Experience Relevance | Industry background, role similarity, years |
| 3 | Role Alignment | Title progression, scope, career direction |
| 4 | Project Relevance | Project complexity, scale, methodologies |
| 5 | Domain Expertise | Specialized knowledge, industry depth |
| 6 | Education Alignment | Degree relevance, certifications, learning |
| 7 | Technical Depth | Architecture, problem complexity, code quality |
| 8 | Leadership & Seniority | Management experience, strategic thinking |
| 9 | Achievements | Quantifiable impact, recognition, results |
| 10 | Risk Factors | Job hopping, gaps, over/under-qualification |

Each category returns a **score (0–10)**, a short **reasoning**, **strengths**, and **concerns**. The overall score is the average scaled to 100.

---

## Tech Stack

**Backend** — deployed on Render via Docker
- [FastAPI](https://fastapi.tiangolo.com/) — REST API server
- [LangChain](https://www.langchain.com/) + [OpenAI](https://platform.openai.com/) `gpt-4o-mini` — LLM calls with structured output
- [Langfuse](https://langfuse.com/) — prompt versioning and observability
- [LangSmith](https://smith.langchain.com/) — LLM tracing and run monitoring
- [PyPDF](https://pypdf.readthedocs.io/) — PDF text extraction
- [httpx](https://www.python-httpx.org/) — async HTTP client for calling the OCR service

**OCR Service** — runs locally, exposed via ngrok
- [FastAPI](https://fastapi.tiangolo.com/) — lightweight microservice
- [OpenOCR](https://github.com/Topdu/OpenOCR) (PyTorch-based) — image text extraction

**Frontend** — deployed on Render via Docker
- [Streamlit](https://streamlit.io/) — interactive web UI
- [Plotly](https://plotly.com/python/) — gauge chart visualizations

---

## Project Structure

```
candidate_fit/
├── backend/
│   ├── app.py                  # FastAPI server — /upload_pdf and /evaluate
│   ├── Dockerfile
│   ├── requirements-docker.txt # Production deps (no streamlit/plotly)
│   ├── requirements.txt        # Local dev deps
│   ├── push_prompts.py         # Deploy prompts to Langfuse
│   ├── .env                    # API keys (not committed)
│   └── prompts/
│       ├── __init__.py
│       ├── skills_match.py
│       ├── experience_relevance.py
│       ├── role_alignment.py
│       ├── project_relevance.py
│       ├── domain_expertise.py
│       ├── education_alignment.py
│       ├── technical_depth.py
│       ├── leadership_seniority.py
│       ├── achievements.py
│       └── risk_factors.py
├── ocr_service/
│   ├── app.py                  # OpenOCR microservice — /ocr
│   ├── Dockerfile
│   └── requirements.txt
└── frontend/
    ├── app.py                  # Streamlit UI
    ├── Dockerfile
    └── requirements.txt
```

---

## Deployment

The backend and frontend are deployed on [Render](https://render.com) as Docker containers pulled from Docker Hub. The OCR service runs locally (Windows) and is tunnelled via ngrok.

### Docker images

| Service | Image |
|---------|-------|
| Backend | `susmithak07/candidate-fit-backend:latest` |
| Frontend | `susmithak07/candidate-fit-frontend:latest` |
| OCR | `susmithak07/candidate-fit-ocr:latest` |

### Render environment variables

**Backend service:**

| Variable | Value |
|----------|-------|
| `OPENAI_API_KEY` | `sk-...` |
| `LANGFUSE_SECRET_KEY` | `sk-lf-...` |
| `LANGFUSE_PUBLIC_KEY` | `pk-lf-...` |
| `LANGFUSE_BASE_URL` | `https://cloud.langfuse.com` |
| `LANGSMITH_TRACING` | `true` |
| `LANGSMITH_ENDPOINT` | `https://api.smith.langchain.com` |
| `LANGSMITH_API_KEY` | `lsv2_...` |
| `LANGSMITH_PROJECT` | `Candidate's fit` |
| `OCR_SERVICE_URL` | your current ngrok URL |

**Frontend service:**

| Variable | Value |
|----------|-------|
| `BACKEND_URL` | `https://candidate-fit-backend.onrender.com` |

---

## Local Setup

### 1. Clone and create virtual environments

**Backend**
```bash
git clone <your-repo-url>
cd candidate_fit/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**OCR Service**
```bash
cd candidate_fit/ocr_service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Frontend**
```bash
cd candidate_fit/frontend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Set up environment variables

Create `backend/.env`:

```env
OPENAI_API_KEY=sk-...

LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_BASE_URL=https://cloud.langfuse.com

LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT="Candidate's fit"

OCR_SERVICE_URL=http://localhost:8003
```

### 3. Push prompts to Langfuse

```bash
cd backend
python push_prompts.py
```

### 4. Start the OCR service

**Option A — Docker (recommended):**
```bash
docker run -d -p 8003:8003 -v ocr-models:/root/.openocr --name ocr-service susmithak07/candidate-fit-ocr:latest
```

**Option B — local venv:**
```bash
cd ocr_service
source venv/bin/activate
uvicorn app:app --port 8003
```

> On first run, OpenOCR will download model weights (~100 MB). Subsequent starts are instant.

### 5. Start the backend

```bash
cd backend
source venv/bin/activate
uvicorn app:app --reload --port 8000
```

### 6. Start the frontend

```bash
cd frontend
source venv/bin/activate
streamlit run app.py
```

The app will be available at `http://localhost:8501`.

---

## How It Works

1. **Upload** — Drop a JD and a Resume in the UI (PDF or image). The backend inspects the file extension:
   - **PDF** → text extracted directly via PyPDF
   - **Image (PNG/JPG/etc.)** → forwarded to the OCR microservice, which runs OpenOCR and returns the extracted text
   - Either way, the text is stored in memory with a UUID.
2. **Evaluate** — Click "Start Evaluation". The backend fires all 10 LLM calls in parallel using `asyncio.gather`, with a semaphore of 3 to respect rate limits. Each call fetches its prompt from Langfuse, compiles it, and calls `gpt-4o-mini` with structured output.
3. **Results** — The frontend renders an overall score gauge and a breakdown page for each category with score, reasoning, strengths, and concerns. The sidebar shows color-coded indicators (🟢 ≥7, 🟡 ≥4, 🔴 <4).

---

## Prompt Management

Prompts live in Langfuse, not hardcoded in the app. This means you can iterate on them, roll back versions, and monitor usage without touching the codebase. `push_prompts.py` is the bridge — it converts Python `{variable}` syntax to Langfuse `{{variable}}` and deploys everything with a `production` label.

---

## Observability

**LangSmith** is wired in for full LLM tracing. Every evaluation run — all 10 parallel LLM calls — is captured as a traced run under the `Candidate's fit` project. No code changes required; tracing is enabled automatically by LangChain when the `LANGSMITH_*` env vars are present.

You can see inputs, outputs, latency, and token usage for each category call at [smith.langchain.com](https://smith.langchain.com).

---

## Notes

- Document storage is **in-memory only** — nothing is persisted between server restarts.
- Evaluations typically complete in ~20 seconds thanks to parallelism (vs ~60s sequential).
- `Risk Factors` is scored inversely — a score of 9–10 means low risk, not high.
- The OCR service must be running and reachable (via ngrok if remote) for image uploads to work. PDF uploads work without it.
