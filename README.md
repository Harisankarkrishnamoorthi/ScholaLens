# ScholaLens — AI-Powered Multi-Document Intelligence Platform

One academic AI workspace serving two distinct user workflows:
1. **Student Mode** — Study chat, material uploads, summaries, MCQ quizzes, learning progress, and personalized revision plan.
2. **Researcher Mode** — Researcher auth flow, paper uploads, research chat, cross-paper comparisons, research gap analysis, and literature survey table.

> **Status:** Phase 1 (Frontend) complete using **mock data adapters**. No backend or real AI/auth services are connected yet.

## Folder Structure

```text
AI-Multi-Document-Intelligence/
├── .gitignore
├── README.md
├── docs/
│   ├── PROJECT_CONTEXT.md
│   ├── ARCHITECTURE.md
│   └── API_CONTRACT.md
└── frontend/
    ├── .env.example
    ├── index.html
    ├── package.json
    ├── tsconfig.json
    ├── vite.config.ts
    └── src/
        ├── App.tsx
        ├── main.tsx
        ├── index.css
        ├── config/apiConfig.ts
        ├── data/mockData.ts
        ├── services/{api.ts, apiClient.ts, mockAdapter.ts}
        ├── types/index.ts
        ├── components/
        │   ├── ui/{Alert, Card, DataTable, FormField, Spinner}.tsx
        │   ├── layout/{Navbar, Sidebar}.tsx
        │   ├── chat/{ChatInterface, MessageBubble}.tsx
        │   └── documents/{DocumentCard, FileUpload}.tsx
        └── pages/
            ├── LandingPage.tsx
            ├── StudentDashboard.tsx
            ├── ResearcherLoginPage.tsx
            ├── ResearcherRegisterPage.tsx
            └── ResearcherDashboard.tsx
```

## Quick Start (Frontend)

On Windows PowerShell where `npm.ps1` may be restricted, use `npm.cmd`:

```powershell
cd frontend
Copy-Item .env.example .env
npm.cmd install
npm.cmd run dev
```

Open the URL printed by Vite (default: `http://localhost:5173`).

## Available Scripts (`frontend/`)

- `npm.cmd run dev` — Start Vite development server
- `npm.cmd run build` — Type-check (`tsc -b`) and create production build in `dist/`
- `npm.cmd run typecheck` — TypeScript check only
- `npm.cmd run preview` — Preview production build locally

## Switching to the Real FastAPI Backend (Phase 2)

Update `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_USE_MOCK_API=false
```

See [docs/API_CONTRACT.md](docs/API_CONTRACT.md) for all expected endpoints and JSON payloads.
