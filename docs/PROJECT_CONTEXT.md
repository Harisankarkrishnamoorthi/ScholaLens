# Project Context — AI-Powered Multi-Document Intelligence Platform

## Overview
- **Platform Name:** ScholaLens (original academic AI SaaS identity)
- **Goal:** Provide a unified multi-document AI workspace for both students and researchers.
- **Current Phase:** Phase 1 — Frontend Development (Completed with mock adapters).

## Phase Tracker
| Phase | Scope | Owner | Status |
| :--- | :--- | :--- | :--- |
| Phase 1 | React + Vite + TS + Tailwind frontend, reusable UI, mock API adapters, docs | Member 1 | Complete |
| Phase 2 | FastAPI backend, real auth, document ingestion/parsing, RAG chat, quiz/comparison/gap APIs | Member 2 | Pending |

## Environment Verified (Phase 1)
- Node.js: `v26.15.1`
- npm: `11.21.3` (via `npm.cmd`; PowerShell blocks `npm.ps1`)
- Git: `git version 2.56.1.windows.2`
- Google Antigravity: Active environment

## Key Design Decisions
- **Tailwind CSS v4** (`@tailwindcss/vite`) for minimal setup and responsive utility styling.
- **Mock-first API layer** (`src/config/apiConfig.ts`, `src/services/api.ts`, `src/services/mockAdapter.ts`) controlled by `VITE_USE_MOCK_API`.
- **Transparent mock labeling:** All simulated AI replies, summaries, quizzes, and research analyses are visibly tagged so fake data is never presented as live AI output.
- **No real secrets or auth:** Demo tokens/profiles live only in browser `localStorage` under `scholalens_demo_*`.
