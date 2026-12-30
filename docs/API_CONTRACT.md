# API Contract (Frontend ↔ FastAPI Backend)

Base URL: `VITE_API_BASE_URL` (default: `http://localhost:8000`)

All endpoints are configured centrally in `frontend/src/config/apiConfig.ts`.
When `VITE_USE_MOCK_API=false`, the frontend attaches `Authorization: Bearer <token>` if present in `localStorage` (`scholalens_demo_token`).

> **Student Mode Guest Header:** Pass `X-Guest-Session-Id: <id>` on student requests to isolate guest sessions, documents, chats, and quiz attempts (defaults to `guest-default` if omitted).

---

## 1. Researcher Registration
`POST /api/auth/researcher/register`

**Request (JSON):**
```json
{
  "fullName": "Dr. Ananya Rao",
  "email": "ananya.rao@university.edu",
  "institutionName": "State Institute of Technology",
  "department": "Computer Science",
  "researchArea": "Natural Language Processing",
  "password": "string (min 8 chars)",
  "confirmPassword": "string (must match password)"
}
```

**Response (201 JSON):**
```json
{
  "token": "jwt-token",
  "tokenType": "bearer",
  "expiresAt": "2026-12-30T11:00:00Z",
  "user": {
    "id": "res-123",
    "fullName": "Dr. Ananya Rao",
    "email": "ananya.rao@university.edu",
    "institutionName": "State Institute of Technology",
    "department": "Computer Science",
    "researchArea": "Natural Language Processing",
    "role": "researcher",
    "createdAt": "2026-12-30T10:00:00Z"
  },
  "isMock": false,
  "message": "Researcher registration successful."
}
```

---

## 2. Researcher Login
`POST /api/auth/researcher/login`

**Request (JSON):**
```json
{
  "email": "ananya.rao@university.edu",
  "password": "string"
}
```

**Response (200 JSON):** Same `AuthResponse` schema as registration.

---

## 3. Researcher Logout & Profile
- `POST /api/auth/researcher/logout` (requires `Authorization: Bearer <token>`) → revokes JWT `jti` in `user_sessions` and returns `{ "message": "Logged out successfully. Token revoked." }`.
- `GET /api/auth/researcher/me` (requires `Authorization: Bearer <token>`) → returns `ResearcherProfileResponse`.

---

## 4. Upload Document
`POST /api/documents/upload` (`multipart/form-data`)

**Form Fields:**
- `file`: binary file (`.pdf`, `.docx`, `.txt`, max 20 MB, MIME & magic-byte validated)
- `mode`: `"student"` | `"researcher"` (`researcher` requires Bearer JWT)

**Response (201 JSON):** `DocumentItem`
```json
{
  "id": "doc-123",
  "name": "paper.pdf",
  "sizeBytes": 124567,
  "fileType": "PDF",
  "mode": "researcher",
  "uploadedAt": "2026-12-30T10:00:00Z",
  "pageCount": 0,
  "status": "processing",
  "summary": null,
  "authors": null,
  "year": null,
  "venue": null,
  "methodology": null,
  "findings": null,
  "limitations": null
}
```

---

## 5. List & Delete Documents
- `GET /api/documents?mode=student|researcher` → `DocumentItem[]` (ownership-filtered)
- `DELETE /api/documents/{document_id}` → `{ "id": "doc-123", "deleted": true, "message": "..." }` (ownership verified; removes file from disk and DB row)

---

## 6. Multi-Document Chat & Sessions
- `GET /api/chat/sessions?mode=student|researcher` → `ChatSession[]` (ownership-filtered)
- `GET /api/chat/sessions/{session_id}/messages` → `ChatMessage[]` (ownership-filtered)
- `POST /api/chat` → persists user message and calls `ai_interface.generate_chat_reply(...)` (**returns HTTP `501` until Phase 3**)

**Request (`POST /api/chat`):**
```json
{
  "sessionId": "sess-123",
  "mode": "student",
  "message": "Summarize key concepts",
  "documentIds": ["doc-stu-1", "doc-stu-2"]
}
```

**Expected Phase 3 Response (200 JSON):**
```json
{
  "sessionId": "sess-123",
  "reply": {
    "id": "msg-456",
    "role": "assistant",
    "content": "Grounded answer...",
    "timestamp": "10:12 AM",
    "citations": ["doc1.pdf (p.4)"],
    "isMock": false
  },
  "isMock": false
}
```

---

## 7. Generate Student MCQ Quiz
`POST /api/student/quizzes/generate` (**returns HTTP `501` until Phase 3**)

**Request (JSON):**
```json
{
  "documentIds": ["doc-stu-1"],
  "difficulty": "intermediate",
  "questionCount": 4
}
```

**Expected Phase 3 Response (200 JSON):**
```json
{
  "quizId": "quiz-123",
  "title": "Practice Quiz (intermediate)",
  "questions": [
    {
      "id": "q-1",
      "topic": "Neural Networks",
      "question": "Question text...",
      "options": [
        { "id": "a", "text": "Option A" },
        { "id": "b", "text": "Option B" }
      ],
      "correctOptionId": "b",
      "explanation": "Why B is correct."
    }
  ],
  "isMock": false
}
```

---

## 8. Submit Student MCQ Quiz
`POST /api/student/quizzes/submit` (**Live — DB grading**)

**Request (JSON):**
```json
{
  "quizId": "quiz-123",
  "answers": { "q-1": "b", "q-2": "c" }
}
```

**Response (200 JSON):**
```json
{
  "quizId": "quiz-123",
  "score": 2,
  "total": 2,
  "percentage": 100,
  "results": [
    {
      "questionId": "q-1",
      "selectedOptionId": "b",
      "correctOptionId": "b",
      "isCorrect": true,
      "explanation": "Why B is correct."
    }
  ],
  "weakTopics": [],
  "isMock": false
}
```

---

## 9. Compare Research Papers
`POST /api/research/compare` (Researcher JWT + document ownership check → **returns HTTP `501` until Phase 3**)

**Request (JSON):** `{ "documentIds": ["doc-res-1", "doc-res-2"] }`

**Expected Phase 3 Response (200 JSON):** `methodologyComparison`, `findingsComparison`, `limitationsAnalysis`, `literatureSurvey[]`, `isMock`.

---

## 10. Analyze Research Gaps
`POST /api/research/gaps` (Researcher JWT + document ownership check → **returns HTTP `501` until Phase 3**)

**Request (JSON):** `{ "documentIds": ["doc-res-1", "doc-res-2"] }`

**Expected Phase 3 Response (200 JSON):** `summary`, `gaps[]`, `isMock`.

---

## 11. Health & Docs
- `GET /health` → `{ "status": "ok", "service": "ScholaLens API", "version": "0.2.0", "database": "connected" }`
- `GET /docs` → Swagger UI
- `GET /openapi.json` → OpenAPI 3 schema

---

## Phase 3 Status Summary
| Endpoint | Status | Notes |
| :--- | :--- | :--- |
| `GET /health`, `/docs`, `/openapi.json` | Live | DB ping + Swagger UI |
| `POST /api/auth/researcher/register` | Live | bcrypt hash + JWT + `user_sessions` |
| `POST /api/auth/researcher/login` | Live | bcrypt verify + JWT |
| `POST /api/auth/researcher/logout` | Live | Revokes JWT `jti` in DB |
| `GET /api/auth/researcher/me` | Live | Protected researcher route |
| `POST /api/documents/upload` | Live | Validates PDF/DOCX/TXT, runs extraction/chunking/FAISS indexing & summary/metadata |
| `GET /api/documents` | Live | Ownership-filtered listing |
| `DELETE /api/documents/{document_id}` | Live | Ownership-verified DB + disk + vector deletion |
| `GET /api/chat/sessions` | Live | Ownership-filtered DB sessions |
| `GET /api/chat/sessions/{session_id}/messages` | Live | Ownership-checked DB messages |
| `POST /api/chat` | Live | Grounded RAG answer + verified citations (or honest insufficient-evidence reply); persists both messages |
| `POST /api/student/quizzes/generate` | Live | LLM or extractive MCQs persisted in DB |
| `POST /api/student/quizzes/submit` | Live | Real DB quiz grading & `weakTopics` calculation |
| `POST /api/research/compare` | Live | Auth + ownership check; comparison & literature survey table |
| `POST /api/research/gaps` | Live | Auth + ownership check; potential evidence-backed gaps |
