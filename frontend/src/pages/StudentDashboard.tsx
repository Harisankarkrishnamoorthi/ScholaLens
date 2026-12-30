import {
  ArrowLeft,
  BookOpen,
  CheckCircle2,
  ClipboardCheck,
  FileText,
  GraduationCap,
  ListChecks,
  MessageSquare,
  TrendingUp,
  Upload,
} from 'lucide-react';
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ChatInterface } from '../components/chat/ChatInterface';
import { DocumentCard } from '../components/documents/DocumentCard';
import { FileUpload } from '../components/documents/FileUpload';
import { Navbar } from '../components/layout/Navbar';
import { Sidebar } from '../components/layout/Sidebar';
import type { SidebarNavItem } from '../components/layout/Sidebar';
import { Alert } from '../components/ui/Alert';
import { Card, StatCard } from '../components/ui/Card';
import { Spinner } from '../components/ui/Spinner';
import {
  INITIAL_LEARNING_PROGRESS,
  INITIAL_REVISION_ITEMS,
} from '../data/mockData';
import { api } from '../services/api';
import type {
  ChatSession,
  DocumentItem,
  QuizGenerateResponse,
  QuizSubmitResponse,
  RevisionItem,
} from '../types';

type StudentTab = 'chat' | 'documents' | 'summaries' | 'quiz' | 'progress' | 'revision';

export function StudentDashboard() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [activeTab, setActiveTab] = useState<StudentTab>('chat');

  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [selectedDocIds, setSelectedDocIds] = useState<string[]>([]);
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState('');
  const [loadingInitial, setLoadingInitial] = useState(true);
  const [chatLoading, setChatLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Quiz state
  const [quizDifficulty, setQuizDifficulty] = useState<'beginner' | 'intermediate' | 'advanced'>('intermediate');
  const [quiz, setQuiz] = useState<QuizGenerateResponse | null>(null);
  const [quizAnswers, setQuizAnswers] = useState<Record<string, string>>({});
  const [quizResult, setQuizResult] = useState<QuizSubmitResponse | null>(null);
  const [quizLoading, setQuizLoading] = useState(false);

  // Revision state
  const [revisions, setRevisions] = useState<RevisionItem[]>(INITIAL_REVISION_ITEMS);

  useEffect(() => {
    let active = true;
    const load = async () => {
      try {
        const [docs, chatSessions] = await Promise.all([
          api.listDocuments('student'),
          api.getChatSessions('student'),
        ]);
        if (!active) return;
        setDocuments(docs);
        setSelectedDocIds(docs.slice(0, 2).map((d) => d.id));
        if (chatSessions.length > 0) {
          setSessions(chatSessions);
          setActiveSessionId(chatSessions[0].id);
        } else {
          const starter: ChatSession = {
            id: `sess-stu-${Date.now()}`,
            title: 'New Study Session',
            mode: 'student',
            updatedAt: new Date().toISOString(),
            messages: [],
          };
          setSessions([starter]);
          setActiveSessionId(starter.id);
        }
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : 'Failed to load workspace.');
      } finally {
        if (active) setLoadingInitial(false);
      }
    };
    void load();
    return () => {
      active = false;
    };
  }, []);

  const activeSession = sessions.find((s) => s.id === activeSessionId) ?? sessions[0];

  const handleNewChat = () => {
    const newSession: ChatSession = {
      id: `sess-stu-${Date.now()}`,
      title: `Study Session ${sessions.length + 1}`,
      mode: 'student',
      updatedAt: new Date().toISOString(),
      messages: [],
    };
    setSessions((prev) => [newSession, ...prev]);
    setActiveSessionId(newSession.id);
    setActiveTab('chat');
  };

  const handleSendMessage = async (text: string) => {
    if (!activeSession) return;
    setError(null);

    const userMsg = {
      id: `u-${Date.now()}`,
      role: 'user' as const,
      content: text,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    const sessionId = activeSession.id;
    const shouldRename = activeSession.messages.length === 0;
    const updatedTitle = shouldRename ? text.slice(0, 32) + (text.length > 32 ? '…' : '') : activeSession.title;

    setSessions((prev) =>
      prev.map((s) =>
        s.id === sessionId
          ? { ...s, title: updatedTitle, messages: [...s.messages, userMsg] }
          : s
      )
    );

    setChatLoading(true);
    try {
      const response = await api.sendChat({
        sessionId,
        mode: 'student',
        message: text,
        documentIds: selectedDocIds,
      });
      setSessions((prev) =>
        prev.map((s) =>
          s.id === sessionId ? { ...s, messages: [...s.messages, response.reply] } : s
        )
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to send message.');
    } finally {
      setChatLoading(false);
    }
  };

  const handleToggleDoc = (docId: string) => {
    setSelectedDocIds((prev) =>
      prev.includes(docId) ? prev.filter((id) => id !== docId) : [...prev, docId]
    );
  };

  const handleUpload = async (file: File) => {
    const newDoc = await api.uploadDocument(file, 'student');
    setDocuments((prev) => [newDoc, ...prev]);
    setSelectedDocIds((prev) => [newDoc.id, ...prev]);
  };

  const handleRemoveDoc = async (docId: string) => {
    try {
      await api.deleteDocument(docId);
      setDocuments((prev) => prev.filter((d) => d.id !== docId));
      setSelectedDocIds((prev) => prev.filter((id) => id !== docId));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete document.');
    }
  };

  const handleGenerateQuiz = async () => {
    setQuizLoading(true);
    setQuizResult(null);
    setQuizAnswers({});
    setError(null);
    try {
      const generated = await api.generateQuiz({
        documentIds: selectedDocIds,
        difficulty: quizDifficulty,
        questionCount: 4,
      });
      setQuiz(generated);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate mock quiz.');
    } finally {
      setQuizLoading(false);
    }
  };

  const handleSubmitQuiz = async () => {
    if (!quiz) return;
    setQuizLoading(true);
    setError(null);
    try {
      const result = await api.submitQuiz({
        quizId: quiz.quizId,
        answers: quizAnswers,
      });
      setQuizResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to grade quiz.');
    } finally {
      setQuizLoading(false);
    }
  };

  const toggleRevision = (id: string) => {
    setRevisions((prev) =>
      prev.map((item) => (item.id === id ? { ...item, completed: !item.completed } : item))
    );
  };

  const navItems: SidebarNavItem[] = [
    { id: 'chat', label: 'Study Chat', icon: <MessageSquare className="h-4 w-4" /> },
    { id: 'documents', label: 'Study Materials', icon: <Upload className="h-4 w-4" />, badge: documents.length },
    { id: 'summaries', label: 'Summaries', icon: <FileText className="h-4 w-4" /> },
    { id: 'quiz', label: 'MCQ Quiz', icon: <ClipboardCheck className="h-4 w-4" /> },
    { id: 'progress', label: 'Learning Progress', icon: <TrendingUp className="h-4 w-4" /> },
    { id: 'revision', label: 'Revision Plan', icon: <ListChecks className="h-4 w-4" /> },
  ];

  const avgMastery = Math.round(
    INITIAL_LEARNING_PROGRESS.reduce((acc, item) => acc + item.masteryPercent, 0) /
      INITIAL_LEARNING_PROGRESS.length
  );
  const completedRevisions = revisions.filter((r) => r.completed).length;

  return (
    <div className="flex min-h-screen flex-col bg-slate-50/40">
      <Navbar
        title="Student Workspace"
        modeBadge={{ label: 'Student Mode', tone: 'blue' }}
        onMenuClick={() => setSidebarOpen(true)}
        rightActions={
          <Link
            to="/"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-50"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Switch Mode
          </Link>
        }
      />

      <div className="flex flex-1">
        <Sidebar
          accent="blue"
          open={sidebarOpen}
          onClose={() => setSidebarOpen(false)}
          navItems={navItems}
          activeTab={activeTab}
          onSelectTab={(id) => setActiveTab(id as StudentTab)}
          onNewChat={handleNewChat}
          sessions={sessions}
          activeSessionId={activeSession?.id || ''}
          onSelectSession={setActiveSessionId}
          footer={
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-100 text-blue-700">
                <GraduationCap className="h-4 w-4" />
              </div>
              <div className="min-w-0">
                <p className="truncate font-semibold text-slate-800">Student Guest</p>
                <p className="text-[11px] text-slate-500">No login required</p>
              </div>
            </div>
          }
        />

        <main className="min-w-0 flex-1 p-4 sm:p-6">
          {error && (
            <Alert
              variant="error"
              message={error}
              onDismiss={() => setError(null)}
              className="mb-4"
            />
          )}

          {loadingInitial ? (
            <div className="flex min-h-[50vh] items-center justify-center">
              <Spinner size="lg" label="Loading student workspace..." />
            </div>
          ) : (
            <>
              {activeTab === 'chat' && activeSession && (
                <ChatInterface
                  title={activeSession.title}
                  subtitle="Ask questions across your uploaded lecture notes and chapters"
                  accent="blue"
                  messages={activeSession.messages}
                  documents={documents}
                  selectedDocIds={selectedDocIds}
                  onToggleDoc={handleToggleDoc}
                  onSendMessage={handleSendMessage}
                  isLoading={chatLoading}
                  quickPrompts={[
                    'Summarize my uploaded study notes',
                    'Explain Round Robin vs SJF',
                    'Quiz me on Database Normalization',
                  ]}
                />
              )}

              {activeTab === 'documents' && (
                <div className="space-y-6">
                  <div>
                    <h1 className="text-2xl font-bold text-slate-900">Study Materials</h1>
                    <p className="mt-1 text-sm text-slate-600">
                      Upload lecture notes, PDFs, or slides. Selected files are used as context in
                      Study Chat and Quiz generation.
                    </p>
                  </div>

                  <FileUpload
                    label="Drop study material here or browse files"
                    accent="blue"
                    onFileUpload={handleUpload}
                  />

                  <div>
                    <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-500">
                      Uploaded Documents ({documents.length})
                    </h2>
                    <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
                      {documents.map((doc) => (
                        <DocumentCard
                          key={doc.id}
                          document={doc}
                          accent="blue"
                          selected={selectedDocIds.includes(doc.id)}
                          onSelect={() => handleToggleDoc(doc.id)}
                          onRemove={() => void handleRemoveDoc(doc.id)}
                        />
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {activeTab === 'summaries' && (
                <div className="space-y-6">
                  <div className="flex flex-wrap items-end justify-between gap-3">
                    <div>
                      <h1 className="text-2xl font-bold text-slate-900">Document Summaries</h1>
                      <p className="mt-1 text-sm text-slate-600">
                        Concise mock overviews of each uploaded study file. Live AI summarization
                        connects in Phase 2.
                      </p>
                    </div>
                    <span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-medium text-amber-800 ring-1 ring-amber-200">
                      Mock Summaries
                    </span>
                  </div>

                  <div className="grid gap-4 lg:grid-cols-2">
                    {documents.map((doc) => (
                      <Card key={doc.id} className="p-5">
                        <div className="flex items-start justify-between gap-3">
                          <div className="flex items-center gap-2.5">
                            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
                              <BookOpen className="h-4 w-4" />
                            </div>
                            <div className="min-w-0">
                              <h2 className="truncate text-sm font-semibold text-slate-900">
                                {doc.name}
                              </h2>
                              <p className="text-xs text-slate-500">
                                {doc.fileType} · {doc.pageCount} pages
                              </p>
                            </div>
                          </div>
                        </div>
                        <p className="mt-3 text-sm leading-relaxed text-slate-700">
                    {doc.summary || 'No summary extracted yet.'}
                  </p>
                        <button
                          type="button"
                          onClick={() => {
                            if (!selectedDocIds.includes(doc.id)) handleToggleDoc(doc.id);
                            setActiveTab('chat');
                          }}
                          className="mt-4 text-xs font-semibold text-blue-700 hover:underline"
                        >
                          Ask follow-up questions in Chat →
                        </button>
                      </Card>
                    ))}
                  </div>
                </div>
              )}

              {activeTab === 'quiz' && (
                <div className="space-y-6">
                  <div className="flex flex-wrap items-center justify-between gap-4">
                    <div>
                      <h1 className="text-2xl font-bold text-slate-900">MCQ Practice Quiz</h1>
                      <p className="mt-1 text-sm text-slate-600">
                        Test your understanding using simulated questions based on the sample study
                        materials.
                      </p>
                    </div>
                    <div className="flex flex-wrap items-center gap-2">
                      <select
                        value={quizDifficulty}
                        onChange={(e) =>
                          setQuizDifficulty(
                            e.target.value as 'beginner' | 'intermediate' | 'advanced'
                          )
                        }
                        aria-label="Quiz difficulty"
                        className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
                      >
                        <option value="beginner">Beginner</option>
                        <option value="intermediate">Intermediate</option>
                        <option value="advanced">Advanced</option>
                      </select>
                      <button
                        type="button"
                        onClick={() => void handleGenerateQuiz()}
                        disabled={quizLoading}
                        className="rounded-xl bg-blue-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700 disabled:opacity-60"
                      >
                        {quiz ? 'Regenerate Quiz' : 'Generate Mock Quiz'}
                      </button>
                    </div>
                  </div>

                  {quizLoading && !quiz && (
                    <Card className="flex justify-center p-10">
                      <Spinner size="md" label="Generating mock questions..." />
                    </Card>
                  )}

                  {!quiz && !quizLoading && (
                    <Card className="p-8 text-center">
                      <ClipboardCheck className="mx-auto h-10 w-10 text-blue-500" />
                      <h2 className="mt-3 text-base font-semibold text-slate-900">
                        Ready to practice?
                      </h2>
                      <p className="mx-auto mt-1 max-w-md text-sm text-slate-600">
                        Click <strong>Generate Mock Quiz</strong> above to load 4 sample MCQs with
                        explanations.
                      </p>
                    </Card>
                  )}

                  {quiz && (
                    <div className="space-y-4">
                      {quizResult && (
                        <Alert
                          variant={quizResult.percentage >= 70 ? 'success' : 'warning'}
                          title={`Mock Quiz Score: ${quizResult.score}/${quizResult.total} (${quizResult.percentage}%)`}
                          message={
                            quizResult.weakTopics.length > 0
                              ? `Suggested topics to revise: ${quizResult.weakTopics.join(', ')}.`
                              : 'Great job! You answered every mock question correctly.'
                          }
                        />
                      )}

                      {quiz.questions.map((q, idx) => {
                        const resultItem = quizResult?.results.find((r) => r.questionId === q.id);
                        return (
                          <Card key={q.id} className="p-5">
                            <div className="flex flex-wrap items-center justify-between gap-2">
                              <span className="rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-semibold text-blue-700">
                                {q.topic}
                              </span>
                              <span className="text-xs text-slate-400">Question {idx + 1}</span>
                            </div>
                            <h3 className="mt-2.5 text-sm font-semibold text-slate-900">
                              {q.question}
                            </h3>

                            <div className="mt-3 grid gap-2 sm:grid-cols-2">
                              {q.options.map((opt) => {
                                const selected = quizAnswers[q.id] === opt.id;
                                const isCorrectOpt = resultItem && opt.id === q.correctOptionId;
                                const isWrongPicked =
                                  resultItem && selected && !resultItem.isCorrect;

                                let stateClass =
                                  'border-slate-200 bg-white text-slate-700 hover:border-blue-300';
                                if (isCorrectOpt) {
                                  stateClass = 'border-emerald-400 bg-emerald-50 text-emerald-900';
                                } else if (isWrongPicked) {
                                  stateClass = 'border-red-300 bg-red-50 text-red-900';
                                } else if (selected) {
                                  stateClass = 'border-blue-500 bg-blue-50 text-blue-900';
                                }

                                return (
                                  <button
                                    key={opt.id}
                                    type="button"
                                    disabled={Boolean(quizResult)}
                                    onClick={() =>
                                      setQuizAnswers((prev) => ({ ...prev, [q.id]: opt.id }))
                                    }
                                    className={`flex items-center gap-2.5 rounded-xl border px-3.5 py-2.5 text-left text-sm transition ${stateClass}`}
                                  >
                                    <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-current/30 text-xs font-bold uppercase">
                                      {opt.id}
                                    </span>
                                    <span>{opt.text}</span>
                                  </button>
                                );
                              })}
                            </div>

                            {resultItem && (
                              <p className="mt-3 rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-700">
                                <strong>Explanation:</strong> {resultItem.explanation}
                              </p>
                            )}
                          </Card>
                        );
                      })}

                      {!quizResult && (
                        <div className="flex justify-end">
                          <button
                            type="button"
                            onClick={() => void handleSubmitQuiz()}
                            disabled={
                              quizLoading ||
                              Object.keys(quizAnswers).length < quiz.questions.length
                            }
                            className="rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
                          >
                            {quizLoading ? 'Grading...' : 'Submit Answers'}
                          </button>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}

              {activeTab === 'progress' && (
                <div className="space-y-6">
                  <div>
                    <h1 className="text-2xl font-bold text-slate-900">Learning Progress</h1>
                    <p className="mt-1 text-sm text-slate-600">
                      Sample mastery snapshot across your uploaded subjects (mock analytics).
                    </p>
                  </div>

                  <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                    <StatCard
                      label="Uploaded Files"
                      value={documents.length}
                      hint="Active study materials"
                      icon={<FileText className="h-5 w-5" />}
                      accent="blue"
                    />
                    <StatCard
                      label="Avg. Mastery (Mock)"
                      value={`${avgMastery}%`}
                      hint="Across 3 sample topics"
                      icon={<TrendingUp className="h-5 w-5" />}
                      accent="purple"
                    />
                    <StatCard
                      label="Chat Sessions"
                      value={sessions.length}
                      hint="Saved in current session"
                      icon={<MessageSquare className="h-5 w-5" />}
                      accent="blue"
                    />
                    <StatCard
                      label="Revision Done"
                      value={`${completedRevisions}/${revisions.length}`}
                      hint="Tasks checked off"
                      icon={<CheckCircle2 className="h-5 w-5" />}
                      accent="emerald"
                    />
                  </div>

                  <Card className="p-5">
                    <h2 className="text-base font-semibold text-slate-900">Topic Mastery Breakdown</h2>
                    <div className="mt-4 space-y-4">
                      {INITIAL_LEARNING_PROGRESS.map((topic) => (
                        <div key={topic.id} className="space-y-1.5">
                          <div className="flex items-center justify-between text-sm">
                            <span className="font-medium text-slate-800">{topic.topic}</span>
                            <span className="font-semibold text-slate-700">
                              {topic.masteryPercent}%
                            </span>
                          </div>
                          <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-100">
                            <div
                              className={`h-full rounded-full transition-all ${
                                topic.status === 'strong'
                                  ? 'bg-emerald-500'
                                  : topic.status === 'in-progress'
                                    ? 'bg-blue-600'
                                    : 'bg-amber-500'
                              }`}
                              style={{ width: `${topic.masteryPercent}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  </Card>
                </div>
              )}

              {activeTab === 'revision' && (
                <div className="space-y-6">
                  <div>
                    <h1 className="text-2xl font-bold text-slate-900">Personalized Revision Plan</h1>
                    <p className="mt-1 text-sm text-slate-600">
                      Recommended mock revision checkpoints ordered by topic mastery.
                    </p>
                  </div>

                  <div className="space-y-3">
                    {revisions.map((item) => (
                      <Card key={item.id} className="p-4">
                        <div className="flex items-start gap-3">
                          <input
                            type="checkbox"
                            checked={item.completed}
                            onChange={() => toggleRevision(item.id)}
                            aria-label={`Mark ${item.title} complete`}
                            className="mt-1 h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                          />
                          <div className="min-w-0 flex-1">
                            <div className="flex flex-wrap items-center justify-between gap-2">
                              <h3
                                className={`text-sm font-semibold ${
                                  item.completed
                                    ? 'text-slate-400 line-through'
                                    : 'text-slate-900'
                                }`}
                              >
                                {item.title}
                              </h3>
                              <span
                                className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold uppercase ${
                                  item.priority === 'high'
                                    ? 'bg-red-50 text-red-700'
                                    : item.priority === 'medium'
                                      ? 'bg-amber-50 text-amber-700'
                                      : 'bg-slate-100 text-slate-600'
                                }`}
                              >
                                {item.priority} priority
                              </span>
                            </div>
                            <p className="mt-1 text-xs text-slate-600">{item.reason}</p>
                            <p className="mt-1.5 text-[11px] text-slate-400">
                              {item.documentName} · ~{item.estimatedMinutes} min
                            </p>
                          </div>
                        </div>
                      </Card>
                    ))}
                  </div>
                </div>
              )}
            </>
          )}
        </main>
      </div>
    </div>
  );
}
