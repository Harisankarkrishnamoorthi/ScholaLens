# Project Context — AI-Powered Multi-Document Intelligence Platform

## Overview
- **Platform Name:** ScholaLens (original academic AI SaaS identity)
- **Goal:** Provide a unified multi-document AI workspace for both students and researchers.
- **Current Phase:** Phase 2 — Backend & Database Development (Complete; AI/RAG deferred to Member 3).

## Phase Tracker
| Phase | Scope | Owner | Status |
| :--- | :--- | :--- | :--- |
| Phase 1 | React + Vite + TS + Tailwind frontend, reusable UI, mock API adapters, docs | Member 1 | Complete |
| Phase 2 | FastAPI backend, PostgreSQL schema, Alembic migration, JWT auth, doc CRUD, quiz grading, AI stubs (`501`) | Member 2 | Complete |
| Phase 3 | Document parsing/chunking, embeddings, RAG chat, quiz generation, paper comparison & gap analysis | Member 3 | Pending |

## Environment Verified
- Node.js: `v26.15.1` / npm: `11.21.3` (via `npm.cmd`)
- Git: `git version 2.56.1.windows.2`
- Python: `3.14.3` / pip: `25.3` (isolated venv at `backend/.venv`)
- PostgreSQL: Not installed locally (schema & Alembic migration built for PostgreSQL; automated tests run on SQLite)

## Key Design Decisions
- **Frontend:** Tailwind CSS v4 + mock-first API layer (`VITE_USE_MOCK_API`). Unchanged in Phase 2.
- **Backend:** FastAPI + SQLAlchemy 2.0 + Alembic + PostgreSQL (`psycopg[binary]`) + `bcrypt` + `PyJWT` (`jti` revocation in `user_sessions`).
- **Student Mode:** Uses `X-Guest-Session-Id` header (defaults to `guest-default` if omitted) tracked in `user_sessions`.
- **AI Boundary:** `backend/app/services/ai_interface.py` isolates all AI-dependent operations and raises HTTP `501 Not Implemented` until Phase 3.
