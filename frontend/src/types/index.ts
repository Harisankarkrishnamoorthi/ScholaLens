export type UserMode = 'student' | 'researcher';

export interface ResearcherProfile {
  id: string;
  fullName: string;
  email: string;
  institutionName: string;
  department: string;
  researchArea: string;
  createdAt: string;
}

export interface ResearcherRegisterRequest {
  fullName: string;
  email: string;
  institutionName: string;
  department: string;
  researchArea: string;
  password: string;
  confirmPassword: string;
}

export interface ResearcherLoginRequest {
  email: string;
  password: string;
}

export interface AuthResponse {
  token: string;
  user: ResearcherProfile;
  isMock: boolean;
  message: string;
}

export interface DocumentItem {
  id: string;
  name: string;
  sizeBytes: number;
  fileType: string;
  mode: UserMode;
  uploadedAt: string;
  pageCount: number;
  status: 'indexed' | 'processing' | 'failed';
  summary: string | null;
  authors?: string | null;
  year?: number | null;
  venue?: string | null;
  methodology?: string | null;
  findings?: string | null;
  limitations?: string | null;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  citations?: string[];
  isMock?: boolean;
}

export interface ChatSession {
  id: string;
  title: string;
  mode: UserMode;
  updatedAt: string;
  messages: ChatMessage[];
}

export interface ChatRequest {
  sessionId: string;
  mode: UserMode;
  message: string;
  documentIds: string[];
}

export interface ChatResponse {
  sessionId: string;
  reply: ChatMessage;
  isMock: boolean;
}

export interface QuizOption {
  id: string;
  text: string;
}

export interface QuizQuestion {
  id: string;
  question: string;
  topic: string;
  options: QuizOption[];
  correctOptionId: string;
  explanation: string;
}

export interface QuizGenerateRequest {
  documentIds: string[];
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  questionCount: number;
}

export interface QuizGenerateResponse {
  quizId: string;
  title: string;
  questions: QuizQuestion[];
  isMock: boolean;
}

export interface QuizSubmitRequest {
  quizId: string;
  answers: Record<string, string>;
}

export interface QuizResultItem {
  questionId: string;
  selectedOptionId: string;
  correctOptionId: string;
  isCorrect: boolean;
  explanation: string;
}

export interface QuizSubmitResponse {
  quizId: string;
  score: number;
  total: number;
  percentage: number;
  results: QuizResultItem[];
  weakTopics: string[];
  isMock: boolean;
}

export interface LearningTopicProgress {
  id: string;
  topic: string;
  masteryPercent: number;
  documentsReviewed: number;
  status: 'strong' | 'in-progress' | 'needs-review';
}

export interface RevisionItem {
  id: string;
  title: string;
  documentName: string;
  priority: 'high' | 'medium' | 'low';
  estimatedMinutes: number;
  reason: string;
  completed: boolean;
}

export interface ResearchCompareRequest {
  documentIds: string[];
}

export interface PaperComparisonRow {
  documentId: string;
  title: string;
  authors: string;
  year: number;
  methodology: string;
  datasetOrSample: string;
  keyFindings: string;
  limitations: string;
}

export interface ResearchCompareResponse {
  methodologyComparison: string;
  findingsComparison: string;
  limitationsAnalysis: string;
  literatureSurvey: PaperComparisonRow[];
  isMock: boolean;
}

export interface ResearchGapsRequest {
  documentIds: string[];
}

export interface ResearchGapItem {
  id: string;
  title: string;
  category: 'Methodological' | 'Dataset' | 'Evaluation' | 'Domain';
  evidence: string;
  opportunity: string;
  severity: 'high' | 'medium' | 'low';
}

export interface ResearchGapsResponse {
  summary: string;
  gaps: ResearchGapItem[];
  isMock: boolean;
}
