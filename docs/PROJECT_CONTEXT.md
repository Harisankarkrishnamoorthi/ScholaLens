# Project Context — AI-Powered Multi-Document Intelligence Platform

## Overview
- **Platform Name:** ScholaLens (original academic AI SaaS identity)
- **Goal:** Unified multi-document AI workspace for students and researchers powered by a shared RAG engine.
- **Current Status:** Phases 1, 2, and 3 complete locally (not deployed to a cloud host yet).

## Phase Tracker
| Phase | Scope | Owner | Status |
| :--- | :--- | :--- | :--- |
| Phase 1 | React + Vite + TS + Tailwind frontend, reusable UI, mock API adapters | Member 1 | Complete |
| Phase 2 | FastAPI backend, PostgreSQL schema, Alembic migration, JWT auth, doc CRUD, quiz grading | Member 2 | Complete |
| Phase 3 | `ai_engine/` (PDF/DOCX/TXT extraction, chunking, FAISS vector store, BM25 reranking, provider-independent LLM, evidence verifier, student/research pipelines, evaluation), backend & frontend integration | Member 3 | Complete |

## Environment Verified
- Node.js: `v26.15.1` / npm: `11.21.3` (via `npm.cmd`)
- Git: `git version 2.56.1.windows.2`
- Python: `3.14.3` / pip: `25.3` (`backend/.venv`)
- AI/ML packages installed in `backend/.venv`: `pypdf 7.4.2`, `python-docx 1.2.0`, `numpy 2.6.0`, `scikit-learn 1.10.0`, `rank-bm25 0.2.2`, `faiss-cpu 1.16.1`
- Optional heavy package (not installed by default): `sentence-transformers` (auto-detected if installed)
- PostgreSQL: Not installed locally (schema/Alembic migration targets PostgreSQL; local tests/smoke checks use SQLite)

## Key Design Decisions
- **Honest grounded fallback:** When `LLM_PROVIDER=none` (default), answers, summaries, MCQs, comparisons, and potential gap suggestions come strictly from extracted document text — no invented claims or fake page numbers.
- **Ownership isolation:** Every vector search, deletion, chat, quiz, comparison, and gap query strictly enforces `owner_key` (`researcher:<id>` or `student:<guest_session_id>`) and selected `documentIds`.
- **Text-only scope:** Does not perform OCR, image, chart, or multimodal parsing in this version.
