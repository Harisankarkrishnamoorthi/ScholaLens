import type {
  ChatSession,
  DocumentItem,
  LearningTopicProgress,
  PaperComparisonRow,
  QuizQuestion,
  ResearchGapItem,
  RevisionItem,
} from '../types';

/**
 * PHASE 1 MOCK DATA ONLY.
 * Clearly separated from real AI/FastAPI services so Member 2 can swap
 * VITE_USE_MOCK_API=false with zero component rewrites.
 */

export const INITIAL_STUDENT_DOCUMENTS: DocumentItem[] = [
  {
    id: 'doc-stu-1',
    name: 'Neural_Networks_Lecture_04.pdf',
    sizeBytes: 2457600,
    fileType: 'PDF',
    mode: 'student',
    uploadedAt: '2026-12-28T09:30:00Z',
    pageCount: 24,
    status: 'indexed',
    summary:
      'Covers perceptrons, activation functions (ReLU, Sigmoid, Tanh), forward propagation, and backpropagation with worked gradient examples.',
  },
  {
    id: 'doc-stu-2',
    name: 'Operating_Systems_Chapter_5_Scheduling.pdf',
    sizeBytes: 1843200,
    fileType: 'PDF',
    mode: 'student',
    uploadedAt: '2026-12-29T14:15:00Z',
    pageCount: 18,
    status: 'indexed',
    summary:
      'Explains CPU scheduling algorithms including FCFS, SJF, Priority, and Round Robin, along with turnaround time and waiting time trade-offs.',
  },
  {
    id: 'doc-stu-3',
    name: 'Database_Normalization_Notes.docx',
    sizeBytes: 614400,
    fileType: 'DOCX',
    mode: 'student',
    uploadedAt: '2026-12-30T08:00:00Z',
    pageCount: 11,
    status: 'indexed',
    summary:
      'Summarizes functional dependencies and step-by-step decomposition into 1NF, 2NF, 3NF, and BCNF to eliminate update anomalies.',
  },
];

export const INITIAL_RESEARCHER_DOCUMENTS: DocumentItem[] = [
  {
    id: 'doc-res-1',
    name: 'Retrieval_Augmented_Generation_Survey_2025.pdf',
    sizeBytes: 3932160,
    fileType: 'PDF',
    mode: 'researcher',
    uploadedAt: '2026-12-26T11:00:00Z',
    pageCount: 32,
    status: 'indexed',
    authors: 'A. Patel, M. Chen, R. Gomez',
    year: 2025,
    venue: 'ACL Findings',
    summary:
      'Systematic review of dense, sparse, and hybrid retrieval strategies coupled with long-context language models for multi-document QA.',
    methodology: 'Systematic literature synthesis of 94 peer-reviewed RAG papers (2020–2025) with unified latency/accuracy benchmark.',
    findings: 'Hybrid BM25 + dense re-ranking improves citation precision by 14.2% over single-stage vector retrieval on multi-hop tasks.',
    limitations: 'Primarily evaluates English Wikipedia-style corpora; limited coverage of domain-specific academic PDFs with tables and equations.',
  },
  {
    id: 'doc-res-2',
    name: 'Cross_Document_Citation_Verification_2024.pdf',
    sizeBytes: 2883584,
    fileType: 'PDF',
    mode: 'researcher',
    uploadedAt: '2026-12-27T16:40:00Z',
    pageCount: 16,
    status: 'indexed',
    authors: 'S. Nair, K. Lindholm',
    year: 2024,
    venue: 'EMNLP',
    summary:
      'Introduces a claim-level natural language inference verifier to detect unsupported citations in generated literature reviews.',
    methodology: 'Fine-tuned encoder-only NLI model evaluated on 4,200 annotated scientific claim–evidence pairs across CS and biomedicine.',
    findings: 'Achieves 0.87 F1 on contradiction detection and cuts hallucinated citation rates from 19% to 6.4% in synthesis pipelines.',
    limitations: 'Struggles with numerical table comparisons and implicit claims spanning three or more source papers.',
  },
  {
    id: 'doc-res-3',
    name: 'Structured_Extraction_Scientific_PDFs_2026.pdf',
    sizeBytes: 4404019,
    fileType: 'PDF',
    mode: 'researcher',
    uploadedAt: '2026-12-29T10:20:00Z',
    pageCount: 21,
    status: 'indexed',
    authors: 'L. Romero, D. Okafor, Y. Tanaka',
    year: 2026,
    venue: 'NeurIPS Workshop',
    summary:
      'Proposes a layout-aware parser that preserves tables, figure captions, and multi-column reading order prior to LLM synthesis.',
    methodology: 'Vision-language layout segmentation paired with graph-based reading-order reconstruction on 1,500 arXiv papers.',
    findings: 'Reduces table-to-text corruption by 38% and improves downstream methodology comparison completeness.',
    limitations: 'High GPU inference cost for large batches (>500 pages) and lower recall on scanned historical PDFs.',
  },
];

export const INITIAL_STUDENT_SESSIONS: ChatSession[] = [
  {
    id: 'sess-stu-1',
    title: 'Backpropagation Basics',
    mode: 'student',
    updatedAt: '2026-12-30T09:10:00Z',
    messages: [
      {
        id: 'm-s1',
        role: 'user',
        content: 'Can you summarize backpropagation from Neural_Networks_Lecture_04.pdf in simple terms?',
        timestamp: '09:08 AM',
      },
      {
        id: 'm-s2',
        role: 'assistant',
        content:
          '[Mock Response] Backpropagation calculates how much each weight contributed to the prediction error using the chain rule. It moves backward from the output layer to the input layer, updating weights via gradient descent to reduce future loss.',
        timestamp: '09:08 AM',
        citations: ['Neural_Networks_Lecture_04.pdf (Mock p.14–18)'],
        isMock: true,
      },
    ],
  },
  {
    id: 'sess-stu-2',
    title: 'Round Robin vs SJF',
    mode: 'student',
    updatedAt: '2026-12-29T18:20:00Z',
    messages: [
      {
        id: 'm-s3',
        role: 'user',
        content: 'When is Round Robin better than Shortest Job First?',
        timestamp: '06:19 PM',
      },
      {
        id: 'm-s4',
        role: 'assistant',
        content:
          '[Mock Response] Round Robin is better for interactive time-sharing systems because it prevents starvation and keeps response time fair. SJF minimizes average waiting time, but can starve long processes if short jobs keep arriving.',
        timestamp: '06:19 PM',
        citations: ['Operating_Systems_Chapter_5_Scheduling.pdf (Mock p.9–12)'],
        isMock: true,
      },
    ],
  },
];

export const INITIAL_RESEARCHER_SESSIONS: ChatSession[] = [
  {
    id: 'sess-res-1',
    title: 'Hybrid Retrieval Trade-offs',
    mode: 'researcher',
    updatedAt: '2026-12-30T10:05:00Z',
    messages: [
      {
        id: 'm-r1',
        role: 'user',
        content: 'Compare the retrieval limitations across my uploaded papers.',
        timestamp: '10:04 AM',
      },
      {
        id: 'm-r2',
        role: 'assistant',
        content:
          '[Mock Response] Across your 3 sample papers, a recurring gap appears around structured academic elements: Patel et al. (2025) note limited evaluation on tables/equations, Nair & Lindholm (2024) struggle with numerical table comparisons, and Romero et al. (2026) highlight high GPU cost for layout-aware parsing at scale.',
        timestamp: '10:04 AM',
        citations: [
          'Retrieval_Augmented_Generation_Survey_2025.pdf',
          'Cross_Document_Citation_Verification_2024.pdf',
          'Structured_Extraction_Scientific_PDFs_2026.pdf',
        ],
        isMock: true,
      },
    ],
  },
];

export const MOCK_QUIZ_QUESTIONS: QuizQuestion[] = [
  {
    id: 'q-1',
    topic: 'Neural Networks',
    question: 'Which mathematical rule enables backpropagation to compute gradients across hidden layers?',
    options: [
      { id: 'a', text: 'Bayes’ Theorem' },
      { id: 'b', text: 'The Chain Rule' },
      { id: 'c', text: 'L’Hôpital’s Rule' },
      { id: 'd', text: 'Cramer’s Rule' },
    ],
    correctOptionId: 'b',
    explanation: 'Backpropagation repeatedly applies the calculus chain rule to propagate loss gradients backward from outputs to weights.',
  },
  {
    id: 'q-2',
    topic: 'CPU Scheduling',
    question: 'Which scheduling algorithm is most susceptible to starvation of long CPU-bound processes?',
    options: [
      { id: 'a', text: 'First-Come, First-Served (FCFS)' },
      { id: 'b', text: 'Round Robin (RR)' },
      { id: 'c', text: 'Shortest Job First (SJF)' },
      { id: 'd', text: 'FIFO with aging' },
    ],
    correctOptionId: 'c',
    explanation: 'SJF prioritizes shorter jobs, so a continuous stream of short arrivals can indefinitely delay long processes.',
  },
  {
    id: 'q-3',
    topic: 'Database Normalization',
    question: 'What primary type of dependency is removed when moving a relation from 2NF to 3NF?',
    options: [
      { id: 'a', text: 'Transitive dependencies' },
      { id: 'b', text: 'Repeating groups' },
      { id: 'c', text: 'Primary keys' },
      { id: 'd', text: 'Foreign key constraints' },
    ],
    correctOptionId: 'a',
    explanation: 'Third Normal Form (3NF) removes transitive dependencies where non-key attributes depend on other non-key attributes.',
  },
  {
    id: 'q-4',
    topic: 'Neural Networks',
    question: 'Why is ReLU widely used in hidden layers instead of Sigmoid?',
    options: [
      { id: 'a', text: 'It always outputs values between 0 and 1' },
      { id: 'b', text: 'It helps mitigate vanishing gradients for positive inputs' },
      { id: 'c', text: 'It eliminates the need for a loss function' },
      { id: 'd', text: 'It guarantees zero overfitting' },
    ],
    correctOptionId: 'b',
    explanation: 'ReLU maintains a constant gradient of 1 for positive activations, reducing vanishing gradients during training.',
  },
];

export const INITIAL_LEARNING_PROGRESS: LearningTopicProgress[] = [
  { id: 'lp-1', topic: 'Neural Networks & Backpropagation', masteryPercent: 78, documentsReviewed: 1, status: 'strong' },
  { id: 'lp-2', topic: 'CPU Scheduling Algorithms', masteryPercent: 62, documentsReviewed: 1, status: 'in-progress' },
  { id: 'lp-3', topic: 'Database Normalization (1NF–BCNF)', masteryPercent: 44, documentsReviewed: 1, status: 'needs-review' },
];

export const INITIAL_REVISION_ITEMS: RevisionItem[] = [
  {
    id: 'rev-1',
    title: 'Practice 3NF vs BCNF decomposition examples',
    documentName: 'Database_Normalization_Notes.docx',
    priority: 'high',
    estimatedMinutes: 20,
    reason: 'Mock mastery score is 44% (lowest across uploaded topics).',
    completed: false,
  },
  {
    id: 'rev-2',
    title: 'Compare Round Robin quantum impact on turnaround time',
    documentName: 'Operating_Systems_Chapter_5_Scheduling.pdf',
    priority: 'medium',
    estimatedMinutes: 15,
    reason: 'Reinforce waiting time calculations before next mock quiz.',
    completed: false,
  },
  {
    id: 'rev-3',
    title: 'Quick review: Vanishing gradient vs ReLU',
    documentName: 'Neural_Networks_Lecture_04.pdf',
    priority: 'low',
    estimatedMinutes: 10,
    reason: 'Scheduled spaced repetition checkpoint.',
    completed: true,
  },
];

export const MOCK_LITERATURE_SURVEY: PaperComparisonRow[] = INITIAL_RESEARCHER_DOCUMENTS.map((doc) => ({
  documentId: doc.id,
  title: doc.name.replace(/_/g, ' ').replace(/\.pdf$/i, ''),
  authors: doc.authors || 'Unknown',
  year: doc.year || 2025,
  methodology: doc.methodology || 'Not extracted yet.',
  datasetOrSample:
    doc.id === 'doc-res-1'
      ? '94 RAG papers (2020–2025)'
      : doc.id === 'doc-res-2'
        ? '4,200 annotated claim–evidence pairs'
        : '1,500 multi-column arXiv PDFs',
  keyFindings: doc.findings || 'Not extracted yet.',
  limitations: doc.limitations || 'Not extracted yet.',
}));

export const MOCK_RESEARCH_GAPS: ResearchGapItem[] = [
  {
    id: 'gap-1',
    title: 'Table- & Equation-Aware Multi-Document Verification',
    category: 'Methodological',
    evidence:
      'Patel et al. (2025) and Nair & Lindholm (2024) both report weaker accuracy when claims reference structured tables or formulas rather than prose.',
    opportunity:
      'Combine layout-preserving parsing (Romero et al., 2026) with a claim-level NLI verifier trained on numeric table cells.',
    severity: 'high',
  },
  {
    id: 'gap-2',
    title: 'Cross-Domain Academic Evaluation Benchmarks',
    category: 'Dataset',
    evidence:
      'Existing benchmarks skew heavily toward English computer science and Wikipedia corpora.',
    opportunity:
      'Construct a multilingual, multi-discipline corpus covering engineering, law, and biomedical systematic reviews.',
    severity: 'high',
  },
  {
    id: 'gap-3',
    title: 'Cost-Efficient Parsing for Large Literature Corpora',
    category: 'Evaluation',
    evidence:
      'Romero et al. (2026) report high GPU overhead above 500 pages, limiting real-time student and researcher workflows.',
    opportunity:
      'Design a tiered parser that routes plain-text pages to lightweight extractors and reserves vision models for figure/table-heavy pages.',
    severity: 'medium',
  },
];
