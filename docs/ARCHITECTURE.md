# Frontend Architecture

## Tech Stack
- **React** + **TypeScript** (`strict: true`)
- **Vite** (dev server & bundler)
- **Tailwind CSS v4** (`@tailwindcss/vite`)
- **React Router** (`BrowserRouter`, 5 routes)
- **Lucide React** (icons)

## Routing Map
| Route | Page | Access |
| :--- | :--- | :--- |
| `/` | `LandingPage` | Public — mode selection |
| `/student` | `StudentDashboard` | Direct access (no login) |
| `/researcher/login` | `ResearcherLoginPage` | Mock login form |
| `/researcher/register` | `ResearcherRegisterPage` | Mock registration form with validation |
| `/researcher/dashboard` | `ResearcherDashboard` | Researcher workspace |

## Data & API Flow
```text
Page / Component
      │
      ▼
src/services/api.ts  (single public facade)
      │
      ├── VITE_USE_MOCK_API !== "false" ──▶ src/services/mockAdapter.ts + src/data/mockData.ts
      │
      └── VITE_USE_MOCK_API === "false" ──▶ src/services/apiClient.ts ──▶ FastAPI (VITE_API_BASE_URL)
```

All endpoint paths live strictly in `src/config/apiConfig.ts`. Shared TypeScript interfaces live in `src/types/index.ts`.

## Reusable Components
- **UI Primitives (`src/components/ui/`):** `Alert`, `Card`, `StatCard`, `DataTable`, `FormField`, `Spinner`
- **Layout (`src/components/layout/`):** `Navbar`, `BrandLogo`, responsive `Sidebar` (desktop dock + mobile drawer)
- **Chat (`src/components/chat/`):** `ChatInterface`, `MessageBubble`
- **Documents (`src/components/documents/`):** `FileUpload` (drag-and-drop + size guard), `DocumentCard`

## Visual System
- White background (`#ffffff`), dark slate text (`#0f172a`), subtle slate borders (`#e2e8f0`)
- Student Mode accent: Blue (`#2563eb`)
- Researcher Mode accent: Purple (`#7c3aed`)
- Mock state indicator: Amber badges/alerts (`#fef3c7` / `#92400e`)
