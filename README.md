# ScholaLens — AI-Powered Multi-Document Intelligence Platform

One academic AI workspace powered by a shared multi-document RAG engine serving two user modes:
1. **Student Mode** — Direct study access, PDF/DOCX/TXT upload, grounded chat with citations, summaries, MCQ generation & grading, learning progress, and revision plan.
2. **Researcher Mode** — Mandatory researcher registration/login (JWT + session revocation), paper uploads, research chat with citations, methodology/findings/limitations comparison, potential research gap analysis, and literature survey table.

> **Status:** All 3 phases complete locally (Frontend + FastAPI Backend/DB + `ai_engine/` RAG pipeline).
> - Default local AI mode uses **FAISS** vector search + **BM25 reranking** + deterministic hashing embeddings + **extractive grounded synthesis** (zero API keys required).
> - Configure `LLM_PROVIDER` (`openai`, `gemini`, or `ollama`) in `backend/.env` for synthesized LLM answers, and optionally install `sentence-transformers` for dense transformer embeddings.
> - **Limitations:** Text-only extraction (no OCR, image, chart, or multimodal parsing). Deployment to a cloud host has not been performed yet.

## Folder Structure

```text
AI-Multi-Document-Intelligence/
├── .gitignore
├── README.md
├── docs/
│   ├── PROJECT_CONTEXT.md
│   ├── ARCHITECTURE.md
│   └── API_CONTRACT.md
├── frontend/                  # Phase 1: React + Vite + TS + Tailwind v4
├── backend/                   # Phase 2: FastAPI + SQLAlchemy 2.0 + Alembic
│   ├── .env.example
│   ├── alembic.ini
│   ├── requirements.txt
│   ├── alembic/versions/0001_initial_schema.py
│   ├── app/
│   │   ├── main.py
│   │   ├── core/{config.py, security.py}
│   │   ├── db/{base.py, session.py}
│   │   ├── models/{researcher, user_session, document, chat, quiz}.py
│   │   ├── schemas/{auth, document, chat, quiz, research}.py
│   │   ├── api/{deps.py, routes/{auth, documents, chat, student, research}.py}
│   │   └── services/{auth_service.py, document_service.py, ai_interface.py}
│   └── tests/
└── ai_engine/                 # Phase 3: Shared RAG & Document Intelligence Engine
    ├── requirements.txt
    ├── models.py
    ├── text_cleaner.py
    ├── text_extractor.py
    ├── chunker.py
    ├── document_processor.py
    ├── embeddings.py
    ├── vector_store.py
    ├── reranker.py
    ├── retriever.py
    ├── prompts.py
    ├── llm_service.py
    ├── evidence_verifier.py
    ├── rag_pipeline.py
    ├── student_ai.py
    ├── research_ai.py
    └── evaluation.py
```

## Run the Full Application Locally

### 1. Backend + AI Engine (`http://localhost:8000`)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pip install -r ..\ai_engine\requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env`:
- Set `DATABASE_URL` (PostgreSQL recommended, or `sqlite:///./scholalens.db` for quick local testing without installing PostgreSQL).
- Set a strong random `JWT_SECRET_KEY`.
- *(Optional)* Set `LLM_PROVIDER` (`openai` / `gemini` / `ollama`), `LLM_MODEL`, and `LLM_API_KEY`.

Run migrations and start FastAPI:

```powershell
.venv\Scripts\alembic.exe upgrade head
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

- Swagger UI: `http://localhost:8000/docs`
- OpenAPI JSON: `http://localhost:8000/openapi.json`
- Health check: `http://localhost:8000/health`

### 2. Frontend (`http://localhost:5173`)

On Windows PowerShell where `npm.ps1` may be restricted, use `npm.cmd`:

```powershell
cd frontend
Copy-Item .env.example .env
# Set VITE_USE_MOCK_API=false to connect to the live FastAPI backend
npm.cmd install
npm.cmd run dev
```

### 3. Tests

```powershell
cd backend
.venv\Scripts\pytest.exe
```

```powershell
cd frontend
npm.cmd run build
```

## Deployment Preparation Checklist

1. Provision a managed PostgreSQL database and set `DATABASE_URL` in production env vars.
2. Generate and inject a strong `JWT_SECRET_KEY` (never commit `.env`).
3. Restrict `CORS_ORIGINS` to your deployed frontend domain.
4. Run `alembic upgrade head` during release and serve FastAPI via `uvicorn` behind HTTPS (e.g., Render / Railway / Fly.io / Docker).
5. Build `frontend/` (`npm.cmd run build`) with `VITE_USE_MOCK_API=false` and `VITE_API_BASE_URL=<deployed-backend-url>`, and host `frontend/dist/`.
6. Configure persistent disk/object storage for `UPLOAD_DIR` and `VECTOR_STORE_DIR` (or migrate vectors to pgvector/Qdrant/managed Chroma).

See [docs/API_CONTRACT.md](docs/API_CONTRACT.md) and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
