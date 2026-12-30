import {
  INITIAL_RESEARCHER_DOCUMENTS,
  INITIAL_RESEARCHER_SESSIONS,
  INITIAL_STUDENT_DOCUMENTS,
  INITIAL_STUDENT_SESSIONS,
  MOCK_LITERATURE_SURVEY,
  MOCK_QUIZ_QUESTIONS,
  MOCK_RESEARCH_GAPS,
} from '../data/mockData';
import type {
  AuthResponse,
  ChatRequest,
  ChatResponse,
  ChatSession,
  DocumentItem,
  QuizGenerateRequest,
  QuizGenerateResponse,
  QuizSubmitRequest,
  QuizSubmitResponse,
  ResearchCompareRequest,
  ResearchCompareResponse,
  ResearcherLoginRequest,
  ResearcherProfile,
  ResearcherRegisterRequest,
  ResearchGapsRequest,
  ResearchGapsResponse,
  UserMode,
} from '../types';

const delay = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

// In-memory store for the browser session so UI actions persist across routes.
let studentDocs: DocumentItem[] = [...INITIAL_STUDENT_DOCUMENTS];
let researcherDocs: DocumentItem[] = [...INITIAL_RESEARCHER_DOCUMENTS];
let registeredResearcher: ResearcherProfile | null = null;

function getTimeLabel(): string {
  return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

export const mockAdapter = {
  async registerResearcher(payload: ResearcherRegisterRequest): Promise<AuthResponse> {
    await delay(500);
    const profile: ResearcherProfile = {
      id: `res-${Date.now()}`,
      fullName: payload.fullName.trim(),
      email: payload.email.trim().toLowerCase(),
      institutionName: payload.institutionName.trim(),
      department: payload.department.trim(),
      researchArea: payload.researchArea.trim(),
      createdAt: new Date().toISOString(),
    };
    registeredResearcher = profile;
    localStorage.setItem('scholalens_demo_user', JSON.stringify(profile));
    localStorage.setItem('scholalens_demo_token', 'mock-jwt-token-phase-1');
    return {
      token: 'mock-jwt-token-phase-1',
      user: profile,
      isMock: true,
      message: 'Demo registration completed locally. No real account was created.',
    };
  },

  async loginResearcher(payload: ResearcherLoginRequest): Promise<AuthResponse> {
    await delay(450);
    const stored = localStorage.getItem('scholalens_demo_user');
    const existing: ResearcherProfile | null = stored ? (JSON.parse(stored) as ResearcherProfile) : registeredResearcher;

    const user: ResearcherProfile =
      existing && existing.email === payload.email.trim().toLowerCase()
        ? existing
        : {
            id: 'res-demo-1',
            fullName: payload.email.split('@')[0].replace(/[._-]/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()),
            email: payload.email.trim().toLowerCase(),
            institutionName: 'Demo University (Mock)',
            department: 'Computer Science',
            researchArea: 'Multi-Document Intelligence',
            createdAt: new Date().toISOString(),
          };

    localStorage.setItem('scholalens_demo_user', JSON.stringify(user));
    localStorage.setItem('scholalens_demo_token', 'mock-jwt-token-phase-1');
    return {
      token: 'mock-jwt-token-phase-1',
      user,
      isMock: true,
      message: 'Signed in using mock authentication (Phase 1 preview).',
    };
  },

  async listDocuments(mode: UserMode): Promise<DocumentItem[]> {
    await delay(250);
    return mode === 'student' ? [...studentDocs] : [...researcherDocs];
  },

  async uploadDocument(file: File, mode: UserMode): Promise<DocumentItem> {
    await delay(600);
    const ext = file.name.split('.').pop()?.toUpperCase() || 'DOC';
    const newDoc: DocumentItem = {
      id: `doc-${mode}-${Date.now()}`,
      name: file.name,
      sizeBytes: file.size,
      fileType: ext,
      mode,
      uploadedAt: new Date().toISOString(),
      pageCount: Math.max(1, Math.round(file.size / 65000)),
      status: 'indexed',
      summary: `[Mock Summary] "${file.name}" was selected locally in Phase 1. Real document parsing and summarization will be connected to FastAPI in Phase 2.`,
      ...(mode === 'researcher'
        ? {
            authors: 'Pending Backend Extraction',
            year: new Date().getFullYear(),
            venue: 'Uploaded Draft',
            methodology: '[Mock] Methodology extraction pending backend NLP pipeline.',
            findings: '[Mock] Key findings extraction pending backend NLP pipeline.',
            limitations: '[Mock] Limitations analysis pending backend NLP pipeline.',
          }
        : {}),
    };

    if (mode === 'student') {
      studentDocs = [newDoc, ...studentDocs];
    } else {
      researcherDocs = [newDoc, ...researcherDocs];
    }
    return newDoc;
  },

  async getChatSessions(mode: UserMode): Promise<ChatSession[]> {
    await delay(200);
    return mode === 'student'
      ? INITIAL_STUDENT_SESSIONS.map((s) => ({ ...s, messages: [...s.messages] }))
      : INITIAL_RESEARCHER_SESSIONS.map((s) => ({ ...s, messages: [...s.messages] }));
  },

  async sendChat(payload: ChatRequest): Promise<ChatResponse> {
    await delay(550);
    const docs = payload.mode === 'student' ? studentDocs : researcherDocs;
    const referencedNames =
      payload.documentIds.length > 0
        ? docs
            .filter((d) => payload.documentIds.includes(d.id))
            .map((d) => d.name)
        : docs.slice(0, 2).map((d) => d.name);

    const lower = payload.message.toLowerCase();
    let content: string;

    if (payload.mode === 'student') {
      if (lower.includes('summary') || lower.includes('summarize')) {
        content = `[Mock Response] Here is a sample study summary across ${referencedNames.length} selected document(s): focus on core definitions, step-by-step derivations, and compare edge cases before attempting the MCQ quiz.`;
      } else if (lower.includes('quiz') || lower.includes('mcq')) {
        content = `[Mock Response] You can generate a practice quiz directly in the "MCQ Quiz" tab. Based on your uploaded notes, I recommend reviewing database normalization and CPU scheduling first.`;
      } else {
        content = `[Mock Response] You asked: "${payload.message}". In Phase 1, this reply is generated by a local mock adapter. When FastAPI RAG is connected, the answer will be grounded directly in your uploaded study materials.`;
      }
    } else {
      if (lower.includes('gap')) {
        content = `[Mock Response] Preliminary mock synthesis highlights a gap around table/equation-aware citation verification and cross-domain benchmarks. Open the "Research Gaps" tab to inspect the structured mock analysis.`;
      } else if (lower.includes('compare') || lower.includes('method')) {
        content = `[Mock Response] Comparing ${referencedNames.length} paper(s): methodologies span literature synthesis, NLI claim verification, and layout-aware PDF parsing. Open the "Comparisons" tab for the side-by-side literature survey table.`;
      } else {
        content = `[Mock Response] Research query received: "${payload.message}". This is a Phase 1 mock response simulating cross-paper synthesis. Real citation-grounded analysis will run via POST /api/chat on the FastAPI backend.`;
      }
    }

    return {
      sessionId: payload.sessionId,
      isMock: true,
      reply: {
        id: `msg-${Date.now()}`,
        role: 'assistant',
        content,
        timestamp: getTimeLabel(),
        citations: referencedNames.length ? referencedNames.map((n) => `${n} (Mock source)`) : undefined,
        isMock: true,
      },
    };
  },

  async generateQuiz(payload: QuizGenerateRequest): Promise<QuizGenerateResponse> {
    await delay(500);
    const count = Math.min(Math.max(1, payload.questionCount), MOCK_QUIZ_QUESTIONS.length);
    return {
      quizId: `quiz-mock-${Date.now()}`,
      title: `Mock Practice Quiz (${payload.difficulty})`,
      questions: MOCK_QUIZ_QUESTIONS.slice(0, count),
      isMock: true,
    };
  },

  async submitQuiz(payload: QuizSubmitRequest): Promise<QuizSubmitResponse> {
    await delay(350);
    const answeredQuestions = MOCK_QUIZ_QUESTIONS.filter((q) => q.id in payload.answers);
    const detailed = answeredQuestions.map((q) => ({
      questionId: q.id,
      selectedOptionId: payload.answers[q.id],
      correctOptionId: q.correctOptionId,
      isCorrect: payload.answers[q.id] === q.correctOptionId,
      explanation: q.explanation,
      topic: q.topic,
    }));

    const score = detailed.filter((item) => item.isCorrect).length;
    const total = detailed.length;
    const weakTopics = Array.from(new Set(detailed.filter((d) => !d.isCorrect).map((d) => d.topic)));

    return {
      quizId: payload.quizId,
      score,
      total,
      percentage: total > 0 ? Math.round((score / total) * 100) : 0,
      results: detailed.map(({ topic: _t, ...rest }) => rest),
      weakTopics,
      isMock: true,
    };
  },

  async compareResearch(payload: ResearchCompareRequest): Promise<ResearchCompareResponse> {
    await delay(450);
    const selectedIds = payload.documentIds;
    const existingRows = MOCK_LITERATURE_SURVEY.filter((row) =>
      selectedIds.length === 0 ? true : selectedIds.includes(row.documentId)
    );
    const extraUploaded = researcherDocs
      .filter(
        (d) =>
          (selectedIds.length === 0 || selectedIds.includes(d.id)) &&
          !existingRows.some((r) => r.documentId === d.id)
      )
      .map((d) => ({
        documentId: d.id,
        title: d.name,
        authors: d.authors || 'Pending extraction',
        year: d.year || new Date().getFullYear(),
        methodology: d.methodology || 'Mock entry awaiting backend extraction.',
        datasetOrSample: 'Pending backend extraction',
        keyFindings: d.findings || 'Mock entry awaiting backend extraction.',
        limitations: d.limitations || 'Mock entry awaiting backend extraction.',
      }));

    return {
      methodologyComparison:
        '[Mock Analysis] Paper 1 conducts a broad systematic benchmark across 94 RAG pipelines; Paper 2 trains a supervised NLI claim verifier; Paper 3 applies vision-language layout segmentation for PDF structure recovery. Together they form a complementary Parse → Retrieve → Verify pipeline.',
      findingsComparison:
        '[Mock Analysis] Hybrid retrieval boosts citation precision (+14.2%), claim-level verification lowers unsupported citations (19% → 6.4%), and layout-aware parsing cuts table corruption (-38%). Gains are strongest when upstream extraction preserves structured fields.',
      limitationsAnalysis:
        '[Mock Analysis] All three sample papers face constraints in compute cost, multilingual/non-CS generalization, or multi-hop numerical reasoning across tables spanning multiple documents.',
      literatureSurvey: [...extraUploaded, ...existingRows],
      isMock: true,
    };
  },

  async analyzeGaps(_payload: ResearchGapsRequest): Promise<ResearchGapsResponse> {
    await delay(450);
    return {
      summary:
        '[Mock Analysis] Three candidate research gaps were synthesized from the sample literature set. Verify against real papers once the FastAPI analysis pipeline is connected.',
      gaps: MOCK_RESEARCH_GAPS,
      isMock: true,
    };
  },
};
