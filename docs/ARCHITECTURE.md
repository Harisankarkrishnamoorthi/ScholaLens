# System Architecture

## Overview
```text
┌───────────────────────────┐      HTTP/JSON + Bearer JWT / X-Guest-Session-Id      ┌───────────────────────────┐
│   frontend/ (Phase 1)     │ ────────────────────────────────────────────────────▶ │   backend/ (Phase 2)      │
│ React + Vite + TS + TW v4 │                                                        │ FastAPI + SQLAlchemy 2.0  │
└───────────────────────────┘                                                        │ Alembic + PostgreSQL      │
                                                                                     └────────────┬──────────────┘
                                                                                                  │
                                                                                     app/services/ai_interface.py
                                                                                                  │
                                                                                                  ▼
                                                                                     ┌───────────────────────────┐
                                                                                     │   ai_engine/ (Phase 3)    │
                                                                                     │ Extract → Clean → Chunk   │
                                                                                     │ Embed → FAISS → BM25      │
                                                                                     │ Verify → LLM / Extractive │
                                                                                     └───────────────────────────┘
```

## Frontend (`frontend/`)
- Routes: `/`, `/student`, `/researcher/login`, `/researcher/register`, `/researcher/dashboard`
- Centralized API config: `src/config/apiConfig.ts`
- `src/services/api.ts` switches between `mockAdapter.ts` and `apiClient.ts` via `VITE_USE_MOCK_API`
- `apiClient.ts` attaches `Authorization: Bearer <token>` and `X-Guest-Session-Id` (persisted in `localStorage`)

## Backend (`backend/`)
- FastAPI + Pydantic v2 + SQLAlchemy 2.0 + Alembic + PostgreSQL (`psycopg[binary]`) + `bcrypt` + `PyJWT` (`jti` revocation in `user_sessions`)
- 8 tables: `researchers`, `user_sessions`, `documents`, `chat_sessions`, `chat_messages`, `quizzes`, `quiz_questions`, `quiz_results`
- Safe error handler, CORS middleware, MIME & magic-byte upload checks, strict ownership verification

## Shared AI Engine (`ai_engine/`)
- `text_cleaner.py` / `text_extractor.py` — PDF (`pypdf`), DOCX (`python-docx`), TXT UTF-8 (text-only; no OCR/images)
- `chunker.py` / `document_processor.py` — Overlapping sentence-aware chunking preserving `document_id`, `filename`, `page_number`, `section`, `owner_key`
- `embeddings.py` — Auto-uses `sentence-transformers` if installed; otherwise deterministic scikit-learn L2-normalized hashing vectors
- `vector_store.py` — Persisted local **FAISS** (`IndexFlatIP`, with NumPy fallback) strictly filtered by `owner_key` and `document_ids`
- `reranker.py` / `retriever.py` — Optional BM25 lexical reranking blended with vector cosine similarity
- `evidence_verifier.py` — Filters fabricated citations and flags insufficient-evidence queries
- `llm_service.py` / `prompts.py` — Provider-independent adapter (`openai` compatible, `gemini`, `ollama`, or `none` extractive mode)
- `rag_pipeline.py` — Full 8-step grounded QA flow
- `student_ai.py` — Summarization, MCQ generation, rule-based revision suggestions
- `research_ai.py` — Paper metadata extraction, comparison, literature survey rows, potential gap suggestions
- `evaluation.py` — Measures retrieval hit rate, keyword coverage, citation validity, insufficient-evidence accuracy, MCQ validity, and latency
