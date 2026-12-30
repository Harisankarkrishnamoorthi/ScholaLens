# API Contract (Frontend ↔ FastAPI Backend)

Base URL: `VITE_API_BASE_URL` (default: `http://localhost:8000`)

All endpoints are configured centrally in `frontend/src/config/apiConfig.ts`.
When `VITE_USE_MOCK_API=false`, the frontend attaches `Authorization: Bearer <token>` if present in `localStorage` (`scholalens_demo_token`).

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

**Response (200/201 JSON):**
```json
{
  "token": "jwt-token",
  "user": {
    "id": "res-123",
    "fullName": "Dr. Ananya Rao",
    "email": "ananya.rao@university.edu",
    "institutionName": "State Institute of Technology",
    "department": "Computer Science",
    "researchArea": "Natural Language Processing",
    "createdAt": "2026-12-30T10:00:00Z"
  },
  "isMock": false,
  "message": "Registration successful"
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

## 3. Upload Document
`POST /api/documents/upload` (`multipart/form-data`)

**Form Fields:**
- `file`: binary file (`.pdf`, `.docx`, `.doc`, `.txt`, `.pptx`, `.md`)
- `mode`: `"student"` | `"researcher"`

**Response (200/201 JSON):** `DocumentItem`
```json
{
  "id": "doc-123",
  "name": "paper.pdf",
  "sizeBytes": 124567,
  "fileType": "PDF",
  "mode": "researcher",
  "uploadedAt": "2026-12-30T10:00:00Z",
  "pageCount": 14,
  "status": "indexed",
  "summary": "Extracted summary...",
  "authors": "Optional (researcher mode)",
  "year": 2025,
  "venue": "Optional",
  "methodology": "Optional",
  "findings": "Optional",
  "limitations": "Optional"
}
```

---

## 4. List Documents
`GET /api/documents?mode=student|researcher`

**Response (200 JSON):** `DocumentItem[]`

---

## 5. Multi-Document Chat
`POST /api/chat`

**Request (JSON):**
```json
{
  "sessionId": "sess-123",
  "mode": "student",
  "message": "Summarize key concepts",
  "documentIds": ["doc-stu-1", "doc-stu-2"]
}
```

**Response (200 JSON):**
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

## 6. List Chat Sessions
`GET /api/chat/sessions?mode=student|researcher`

**Response (200 JSON):** `ChatSession[]`
```json
[
  {
    "id": "sess-123",
    "title": "Backpropagation Basics",
    "mode": "student",
    "updatedAt": "2026-12-30T09:10:00Z",
    "messages": []
  }
]
```

---

## 7. Generate Student MCQ Quiz
`POST /api/student/quizzes/generate`

**Request (JSON):**
```json
{
  "documentIds": ["doc-stu-1"],
  "difficulty": "intermediate",
  "questionCount": 4
}
```

**Response (200 JSON):**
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
`POST /api/student/quizzes/submit`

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
`POST /api/research/compare`

**Request (JSON):**
```json
{
  "documentIds": ["doc-res-1", "doc-res-2"]
}
```

**Response (200 JSON):**
```json
{
  "methodologyComparison": "Narrative comparison...",
  "findingsComparison": "Narrative comparison...",
  "limitationsAnalysis": "Narrative analysis...",
  "literatureSurvey": [
    {
      "documentId": "doc-res-1",
      "title": "Paper Title",
      "authors": "A. Patel et al.",
      "year": 2025,
      "methodology": "...",
      "datasetOrSample": "...",
      "keyFindings": "...",
      "limitations": "..."
    }
  ],
  "isMock": false
}
```

---

## 10. Analyze Research Gaps
`POST /api/research/gaps`

**Request (JSON):**
```json
{
  "documentIds": ["doc-res-1", "doc-res-2"]
}
```

**Response (200 JSON):**
```json
{
  "summary": "Overview of candidate research gaps...",
  "gaps": [
    {
      "id": "gap-1",
      "title": "Gap title",
      "category": "Methodological",
      "evidence": "Observed limitation across papers...",
      "opportunity": "Suggested research direction...",
      "severity": "high"
    }
  ],
  "isMock": false
}
```
