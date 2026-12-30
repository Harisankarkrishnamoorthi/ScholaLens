import { API_CONFIG } from '../config/apiConfig';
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
  ResearcherRegisterRequest,
  ResearchGapsRequest,
  ResearchGapsResponse,
  UserMode,
} from '../types';
import { httpRequest } from './apiClient';
import { mockAdapter } from './mockAdapter';

/**
 * Unified API facade used by all UI components.
 * When VITE_USE_MOCK_API=false, calls automatically hit the FastAPI backend
 * using the endpoints defined in src/config/apiConfig.ts.
 */
export const api = {
  registerResearcher(payload: ResearcherRegisterRequest): Promise<AuthResponse> {
    if (API_CONFIG.useMockApi) return mockAdapter.registerResearcher(payload);
    return httpRequest<AuthResponse>(API_CONFIG.endpoints.researcherRegister, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  loginResearcher(payload: ResearcherLoginRequest): Promise<AuthResponse> {
    if (API_CONFIG.useMockApi) return mockAdapter.loginResearcher(payload);
    return httpRequest<AuthResponse>(API_CONFIG.endpoints.researcherLogin, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  listDocuments(mode: UserMode): Promise<DocumentItem[]> {
    if (API_CONFIG.useMockApi) return mockAdapter.listDocuments(mode);
    const query = `?mode=${encodeURIComponent(mode)}`;
    return httpRequest<DocumentItem[]>(`${API_CONFIG.endpoints.listDocuments}${query}`);
  },

  deleteDocument(documentId: string): Promise<{ id: string; deleted: boolean; message: string }> {
    if (API_CONFIG.useMockApi) {
      return Promise.resolve({ id: documentId, deleted: true, message: 'Removed locally.' });
    }
    return httpRequest<{ id: string; deleted: boolean; message: string }>(
      `${API_CONFIG.endpoints.listDocuments}/${encodeURIComponent(documentId)}`,
      { method: 'DELETE' }
    );
  },

  uploadDocument(file: File, mode: UserMode): Promise<DocumentItem> {
    if (API_CONFIG.useMockApi) return mockAdapter.uploadDocument(file, mode);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('mode', mode);
    return httpRequest<DocumentItem>(API_CONFIG.endpoints.uploadDocument, {
      method: 'POST',
      body: formData,
    });
  },

  getChatSessions(mode: UserMode): Promise<ChatSession[]> {
    if (API_CONFIG.useMockApi) return mockAdapter.getChatSessions(mode);
    const query = `?mode=${encodeURIComponent(mode)}`;
    return httpRequest<ChatSession[]>(`${API_CONFIG.endpoints.chatSessions}${query}`);
  },

  sendChat(payload: ChatRequest): Promise<ChatResponse> {
    if (API_CONFIG.useMockApi) return mockAdapter.sendChat(payload);
    return httpRequest<ChatResponse>(API_CONFIG.endpoints.chat, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  generateQuiz(payload: QuizGenerateRequest): Promise<QuizGenerateResponse> {
    if (API_CONFIG.useMockApi) return mockAdapter.generateQuiz(payload);
    return httpRequest<QuizGenerateResponse>(API_CONFIG.endpoints.generateQuiz, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  submitQuiz(payload: QuizSubmitRequest): Promise<QuizSubmitResponse> {
    if (API_CONFIG.useMockApi) return mockAdapter.submitQuiz(payload);
    return httpRequest<QuizSubmitResponse>(API_CONFIG.endpoints.submitQuiz, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  compareResearch(payload: ResearchCompareRequest): Promise<ResearchCompareResponse> {
    if (API_CONFIG.useMockApi) return mockAdapter.compareResearch(payload);
    return httpRequest<ResearchCompareResponse>(API_CONFIG.endpoints.compareResearch, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  analyzeGaps(payload: ResearchGapsRequest): Promise<ResearchGapsResponse> {
    if (API_CONFIG.useMockApi) return mockAdapter.analyzeGaps(payload);
    return httpRequest<ResearchGapsResponse>(API_CONFIG.endpoints.researchGaps, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },
};
