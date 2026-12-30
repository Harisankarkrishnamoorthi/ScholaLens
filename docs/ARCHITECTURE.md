# System Architecture

## Frontend (Phase 1 — `frontend/`)
- **Stack:** React + TypeScript (`strict: true`) + Vite + Tailwind CSS v4 + React Router + Lucide React
- **Routes:** `/` (`LandingPage`), `/student` (`StudentDashboard`), `/researcher/login`, `/researcher/register`, `/researcher/dashboard`
- **API Facade:** `src/services/api.ts` switches between `src/services/mockAdapter.ts` and `src/services/apiClient.ts` via `VITE_USE_MOCK_API`. All URLs live in `src/config/apiConfig.ts`.
- **Visual System:** White background, dark slate text, Blue (`#2563eb`) for Student Mode, Purple (`#7c3aed`) for Researcher Mode, Amber badges for mock state.

## Backend (Phase 2 — `backend/`)
- **Stack:** FastAPI + Pydantic v2 + SQLAlchemy 2.0 + Alembic + PostgreSQL (`psycopg[binary]`) + `bcrypt` + `PyJWT`
- **Layers:**
  - `app/main.py` — FastAPI app, CORS, safe exception handler, `/health`, Swagger (`/docs`, `/openapi.json`)
  - `app/core/` — Environment settings (`config.py`) and bcrypt/JWT utilities (`security.py`)
  - `app/db/` — Declarative base (`base.py`), engine/session management (`session.py`)
  - `app/models/` — 8 SQLAlchemy tables (portable types for PostgreSQL & SQLite tests)
  - `app/schemas/` — Request/response Pydantic contracts aligned with Member 1
  - `app/api/deps.py` — JWT verification, `user_sessions` revocation check, role guard, guest session tracking
  - `app/api/routes/` — `auth`, `documents`, `chat`, `student`, `research`
  - `app/services/` — `auth_service.py`, `document_service.py`, `ai_interface.py` (Member 3 boundary)

## Database Schema (`0001_initial_schema`)
1. `researchers` — Account details, unique `email`, bcrypt `password_hash`, `role`, `is_active`
2. `user_sessions` — JWT revocation (`token_jti`, `is_revoked`, `revoked_at`) and Student `guest_session_id`
3. `documents` — Unique ID, ownership FK/guest ID, `mode`, safe `stored_filename`, metadata, deferred AI fields (`summary`, `authors`, `methodology`, `findings`, `limitations`)
4. `chat_sessions` — Conversation threads owned by researcher or student guest
5. `chat_messages` — Ordered messages (`role`, `content`, JSON `citations`, `is_mock`)
6. `quizzes` — Generated quiz metadata & referenced `document_ids`
7. `quiz_questions` — Options (JSON), `correct_option_id`, `explanation`, `order_index`
8. `quiz_results` — Submitted answers (JSON), `score`, `total`, `percentage`, `weak_topics`

## Request Flow
```text
Frontend / Client
      │
      ▼
FastAPI Routes (validation + auth/guest deps)
      │
      ├── Implemented (Phase 2): auth_service, document_service, DB chat history, quiz grading
      │
      └── Deferred (Phase 3): ai_interface.py ──▶ HTTP 501 (Member 3 plugs in RAG/LLM)
```
