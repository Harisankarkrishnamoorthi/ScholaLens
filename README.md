# ScholaLens — AI-Powered Multi-Document Intelligence Platform

One academic AI workspace serving two distinct user workflows:
1. **Student Mode** — Direct study access, document uploads, chat history, summaries/quizzes, and learning analytics.
2. **Researcher Mode** — Mandatory researcher registration/login, institution & department profile, paper uploads, research chat, comparisons, gap analysis, and literature survey table.

> **Status:**
> - **Phase 1 (Frontend):** Complete with mock data adapters (`frontend/`).
> - **Phase 2 (Backend & Database):** Complete (`backend/` — FastAPI, SQLAlchemy 2.0, PostgreSQL schema, Alembic migration, JWT auth + token revocation, document upload/management, quiz grading).
> - **Phase 3 (AI / RAG Pipeline):** Pending (Member 3). AI-dependent endpoints return HTTP `501 Not Implemented` — no fake AI answers.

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
└── backend/                   # Phase 2: FastAPI + SQLAlchemy + Alembic
    ├── .env.example
    ├── alembic.ini
    ├── requirements.txt
    ├── pytest.ini
    ├── alembic/versions/0001_initial_schema.py
    ├── app/
    │   ├── main.py
    │   ├── core/{config.py, security.py}
    │   ├── db/{base.py, session.py}
    │   ├── models/{researcher, user_session, document, chat, quiz}.py
    │   ├── schemas/{auth, document, chat, quiz, research}.py
    │   ├── api/{deps.py, routes/{auth, documents, chat, student, research}.py}
    │   └── services/{auth_service.py, document_service.py, ai_interface.py}
    └── tests/
```

## Quick Start — Frontend

On Windows PowerShell where `npm.ps1` may be restricted, use `npm.cmd`:

```powershell
cd frontend
Copy-Item .env.example .env
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:5173`.

## Quick Start — Backend (Phase 2)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit backend/.env with your PostgreSQL DATABASE_URL and a strong JWT_SECRET_KEY
.venv\Scripts\alembic.exe upgrade head
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

- Swagger UI: `http://localhost:8000/docs`
- OpenAPI JSON: `http://localhost:8000/openapi.json`
- Health check: `http://localhost:8000/health`

Run backend tests (uses isolated in-memory SQLite; no PostgreSQL server needed):

```powershell
cd backend
.venv\Scripts\pytest.exe
```

## Connecting Frontend to Backend

Update `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_USE_MOCK_API=false
```

See [docs/API_CONTRACT.md](docs/API_CONTRACT.md) for all endpoints and schemas.
