/**
 * Centralized API configuration.
 * All backend endpoint URLs live here so switching from mock adapters
 * to the FastAPI backend requires zero UI changes.
 */
export const API_CONFIG = {
  baseUrl: (import.meta.env.VITE_API_BASE_URL as string | undefined) || 'http://localhost:8000',
  useMockApi: (import.meta.env.VITE_USE_MOCK_API as string | undefined) !== 'false',
  timeoutMs: 30000,
  endpoints: {
    researcherRegister: '/api/auth/researcher/register',
    researcherLogin: '/api/auth/researcher/login',
    uploadDocument: '/api/documents/upload',
    listDocuments: '/api/documents',
    chat: '/api/chat',
    chatSessions: '/api/chat/sessions',
    generateQuiz: '/api/student/quizzes/generate',
    submitQuiz: '/api/student/quizzes/submit',
    compareResearch: '/api/research/compare',
    researchGaps: '/api/research/gaps',
  },
} as const;

export function buildApiUrl(endpoint: string): string {
  return `${API_CONFIG.baseUrl.replace(/\/$/, '')}${endpoint}`;
}
