import {
  FileText,
  FlaskConical,
  GitCompare,
  Lightbulb,
  LogOut,
  MessageSquare,
  Table2,
  Upload,
} from 'lucide-react';
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ChatInterface } from '../components/chat/ChatInterface';
import { DocumentCard } from '../components/documents/DocumentCard';
import { FileUpload } from '../components/documents/FileUpload';
import { Navbar } from '../components/layout/Navbar';
import { Sidebar } from '../components/layout/Sidebar';
import type { SidebarNavItem } from '../components/layout/Sidebar';
import { Alert } from '../components/ui/Alert';
import { Card } from '../components/ui/Card';
import { DataTable } from '../components/ui/DataTable';
import type { TableColumn } from '../components/ui/DataTable';
import { Spinner } from '../components/ui/Spinner';
import { api } from '../services/api';
import type {
  ChatSession,
  DocumentItem,
  PaperComparisonRow,
  ResearchCompareResponse,
  ResearcherProfile,
  ResearchGapsResponse,
} from '../types';

type ResearcherTab = 'chat' | 'papers' | 'summaries' | 'compare' | 'gaps' | 'survey';

export function ResearcherDashboard() {
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [activeTab, setActiveTab] = useState<ResearcherTab>('chat');

  const [profile, setProfile] = useState<ResearcherProfile | null>(null);
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [selectedDocIds, setSelectedDocIds] = useState<string[]>([]);
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState('');
  const [comparison, setComparison] = useState<ResearchCompareResponse | null>(null);
  const [gapAnalysis, setGapAnalysis] = useState<ResearchGapsResponse | null>(null);
  const [loadingInitial, setLoadingInitial] = useState(true);
  const [chatLoading, setChatLoading] = useState(false);
  const [analysisLoading, setAnalysisLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const stored = localStorage.getItem('scholalens_demo_user');
    if (stored) {
      try {
        setProfile(JSON.parse(stored) as ResearcherProfile);
      } catch {
        setProfile(null);
      }
    }

    let active = true;
    const load = async () => {
      try {
        const [docs, chatSessions, comp, gaps] = await Promise.all([
          api.listDocuments('researcher'),
          api.getChatSessions('researcher'),
          api.compareResearch({ documentIds: [] }),
          api.analyzeGaps({ documentIds: [] }),
        ]);
        if (!active) return;
        setDocuments(docs);
        setSelectedDocIds(docs.map((d) => d.id));
        setComparison(comp);
        setGapAnalysis(gaps);
        if (chatSessions.length > 0) {
          setSessions(chatSessions);
          setActiveSessionId(chatSessions[0].id);
        } else {
          const starter: ChatSession = {
            id: `sess-res-${Date.now()}`,
            title: 'New Research Thread',
            mode: 'researcher',
            updatedAt: new Date().toISOString(),
            messages: [],
          };
          setSessions([starter]);
          setActiveSessionId(starter.id);
        }
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : 'Failed to load dashboard.');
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

  const handleLogout = () => {
    localStorage.removeItem('scholalens_demo_token');
    localStorage.removeItem('scholalens_demo_user');
    navigate('/researcher/login');
  };

  const handleNewChat = () => {
    const newSession: ChatSession = {
      id: `sess-res-${Date.now()}`,
      title: `Research Thread ${sessions.length + 1}`,
      mode: 'researcher',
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
    const sessionId = activeSession.id;
    const shouldRename = activeSession.messages.length === 0;
    const updatedTitle = shouldRename ? text.slice(0, 32) + (text.length > 32 ? '…' : '') : activeSession.title;

    setSessions((prev) =>
      prev.map((s) =>
        s.id === sessionId
          ? {
              ...s,
              title: updatedTitle,
              messages: [
                ...s.messages,
                {
                  id: `u-${Date.now()}`,
                  role: 'user',
                  content: text,
                  timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                },
              ],
            }
          : s
      )
    );

    setChatLoading(true);
    try {
      const response = await api.sendChat({
        sessionId,
        mode: 'researcher',
        message: text,
        documentIds: selectedDocIds,
      });
      setSessions((prev) =>
        prev.map((s) =>
          s.id === sessionId ? { ...s, messages: [...s.messages, response.reply] } : s
        )
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to send research query.');
    } finally {
      setChatLoading(false);
    }
  };

  const handleToggleDoc = (docId: string) => {
    setSelectedDocIds((prev) =>
      prev.includes(docId) ? prev.filter((id) => id !== docId) : [...prev, docId]
    );
  };

  const refreshAnalysis = async (docIds: string[]) => {
    setAnalysisLoading(true);
    setError(null);
    try {
      const [comp, gaps] = await Promise.all([
        api.compareResearch({ documentIds: docIds }),
        api.analyzeGaps({ documentIds: docIds }),
      ]);
      setComparison(comp);
      setGapAnalysis(gaps);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to refresh mock analysis.');
    } finally {
      setAnalysisLoading(false);
    }
  };

  const handleUpload = async (file: File) => {
    const newDoc = await api.uploadDocument(file, 'researcher');
    setDocuments((prev) => [newDoc, ...prev]);
    const nextSelected = [newDoc.id, ...selectedDocIds];
    setSelectedDocIds(nextSelected);
    await refreshAnalysis(nextSelected);
  };

  const handleRemoveDoc = async (docId: string) => {
    try {
      await api.deleteDocument(docId);
      setDocuments((prev) => prev.filter((d) => d.id !== docId));
      setSelectedDocIds((prev) => prev.filter((id) => id !== docId));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete paper.');
    }
  };

  const navItems: SidebarNavItem[] = [
    { id: 'chat', label: 'Research Chat', icon: <MessageSquare className="h-4 w-4" /> },
    { id: 'papers', label: 'Research Papers', icon: <Upload className="h-4 w-4" />, badge: documents.length },
    { id: 'summaries', label: 'Paper Summaries', icon: <FileText className="h-4 w-4" /> },
    { id: 'compare', label: 'Comparisons', icon: <GitCompare className="h-4 w-4" /> },
    { id: 'gaps', label: 'Research Gaps', icon: <Lightbulb className="h-4 w-4" /> },
    { id: 'survey', label: 'Literature Survey', icon: <Table2 className="h-4 w-4" /> },
  ];

  const surveyColumns: TableColumn<PaperComparisonRow>[] = [
    {
      key: 'title',
      header: 'Paper',
      render: (row) => (
        <div className="min-w-[180px]">
          <p className="font-semibold text-slate-900">{row.title}</p>
          <p className="mt-0.5 text-xs text-slate-500">
            {row.authors} · {row.year}
          </p>
        </div>
      ),
    },
    {
      key: 'methodology',
      header: 'Methodology',
      render: (row) => <p className="min-w-[200px] text-xs leading-relaxed">{row.methodology}</p>,
    },
    {
      key: 'dataset',
      header: 'Dataset / Scope',
      render: (row) => <p className="min-w-[150px] text-xs leading-relaxed">{row.datasetOrSample}</p>,
    },
    {
      key: 'findings',
      header: 'Key Findings',
      render: (row) => <p className="min-w-[200px] text-xs leading-relaxed">{row.keyFindings}</p>,
    },
    {
      key: 'limitations',
      header: 'Limitations',
      render: (row) => <p className="min-w-[200px] text-xs leading-relaxed">{row.limitations}</p>,
    },
  ];

  return (
    <div className="flex min-h-screen flex-col bg-slate-50/40">
      <Navbar
        title="Researcher Workspace"
        modeBadge={{ label: 'Researcher Mode', tone: 'purple' }}
        onMenuClick={() => setSidebarOpen(true)}
        rightActions={
          <button
            type="button"
            onClick={handleLogout}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-50"
          >
            <LogOut className="h-3.5 w-3.5" />
            Sign Out
          </button>
        }
      />

      <div className="flex flex-1">
        <Sidebar
          accent="purple"
          open={sidebarOpen}
          onClose={() => setSidebarOpen(false)}
          navItems={navItems}
          activeTab={activeTab}
          onSelectTab={(id) => setActiveTab(id as ResearcherTab)}
          onNewChat={handleNewChat}
          sessions={sessions}
          activeSessionId={activeSession?.id || ''}
          onSelectSession={setActiveSessionId}
          footer={
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-purple-100 text-purple-700">
                <FlaskConical className="h-4 w-4" />
              </div>
              <div className="min-w-0">
                <p className="truncate font-semibold text-slate-800">
                  {profile?.fullName || 'Demo Researcher'}
                </p>
                <p className="truncate text-[11px] text-slate-500">
                  {profile?.institutionName || 'Mock Session'}
                </p>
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
              <Spinner size="lg" label="Loading researcher workspace..." />
            </div>
          ) : (
            <>
              {activeTab === 'chat' && activeSession && (
                <ChatInterface
                  title={activeSession.title}
                  subtitle="Synthesize methodologies, findings, and limitations across uploaded papers"
                  accent="purple"
                  messages={activeSession.messages}
                  documents={documents}
                  selectedDocIds={selectedDocIds}
                  onToggleDoc={handleToggleDoc}
                  onSendMessage={handleSendMessage}
                  isLoading={chatLoading}
                  quickPrompts={[
                    'Compare methodologies across my papers',
                    'Identify potential research gaps',
                    'Summarize shared limitations',
                  ]}
                />
              )}

              {activeTab === 'papers' && (
                <div className="space-y-6">
                  <div>
                    <h1 className="text-2xl font-bold text-slate-900">Research Papers</h1>
                    <p className="mt-1 text-sm text-slate-600">
                      Upload peer-reviewed papers or preprints to include in comparisons, gap
                      analysis, and the literature survey table.
                    </p>
                  </div>

                  <FileUpload
                    label="Drop research papers here or browse files"
                    accent="purple"
                    onFileUpload={handleUpload}
                  />

                  <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
                    {documents.map((doc) => (
                      <DocumentCard
                        key={doc.id}
                        document={doc}
                        accent="purple"
                        selected={selectedDocIds.includes(doc.id)}
                        onSelect={() => handleToggleDoc(doc.id)}
                        onRemove={() => void handleRemoveDoc(doc.id)}
                      />
                    ))}
                  </div>
                </div>
              )}

              {activeTab === 'summaries' && (
                <div className="space-y-6">
                  <div className="flex flex-wrap items-end justify-between gap-3">
                    <div>
                      <h1 className="text-2xl font-bold text-slate-900">Paper Summaries</h1>
                      <p className="mt-1 text-sm text-slate-600">
                        Structured mock summaries for each research paper in your corpus.
                      </p>
                    </div>
                    <span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-medium text-amber-800 ring-1 ring-amber-200">
                      Mock Extraction
                    </span>
                  </div>

                  <div className="space-y-4">
                    {documents.map((doc) => (
                      <Card key={doc.id} className="p-5">
                        <div className="flex flex-wrap items-start justify-between gap-2">
                          <div>
                            <h2 className="text-base font-semibold text-slate-900">{doc.name}</h2>
                            <p className="mt-0.5 text-xs text-slate-500">
                              {doc.authors || 'Unknown Authors'} · {doc.venue || 'Uploaded'} ·{' '}
                              {doc.year || 'N/A'}
                            </p>
                          </div>
                          <span className="rounded-full bg-purple-50 px-2.5 py-0.5 text-xs font-semibold text-purple-700">
                            {doc.pageCount} pages
                          </span>
                        </div>
                        <p className="mt-3 text-sm leading-relaxed text-slate-700">{doc.summary}</p>
                        <div className="mt-4 grid gap-3 border-t border-slate-100 pt-4 md:grid-cols-3">
                          <div>
                            <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                              Methodology
                            </p>
                            <p className="mt-1 text-xs leading-relaxed text-slate-700">
                              {doc.methodology}
                            </p>
                          </div>
                          <div>
                            <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                              Key Findings
                            </p>
                            <p className="mt-1 text-xs leading-relaxed text-slate-700">
                              {doc.findings}
                            </p>
                          </div>
                          <div>
                            <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                              Limitations
                            </p>
                            <p className="mt-1 text-xs leading-relaxed text-slate-700">
                              {doc.limitations}
                            </p>
                          </div>
                        </div>
                      </Card>
                    ))}
                  </div>
                </div>
              )}

              {activeTab === 'compare' && (
                <div className="space-y-6">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <h1 className="text-2xl font-bold text-slate-900">
                        Methodology, Findings & Limitations
                      </h1>
                      <p className="mt-1 text-sm text-slate-600">
                        Cross-paper comparison generated via mock adapter (
                        <code className="rounded bg-slate-100 px-1 py-0.5 text-xs">
                          POST /api/research/compare
                        </code>
                        ).
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => void refreshAnalysis(selectedDocIds)}
                      disabled={analysisLoading}
                      className="rounded-xl bg-purple-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-purple-700 disabled:opacity-60"
                    >
                      {analysisLoading ? 'Refreshing...' : 'Re-run Comparison'}
                    </button>
                  </div>

                  {comparison && (
                    <div className="grid gap-4 lg:grid-cols-3">
                      <Card className="p-5">
                        <span className="inline-flex rounded-full bg-purple-50 px-2.5 py-0.5 text-xs font-semibold text-purple-700">
                          Methodology Comparison
                        </span>
                        <p className="mt-3 text-sm leading-relaxed text-slate-700">
                          {comparison.methodologyComparison}
                        </p>
                      </Card>
                      <Card className="p-5">
                        <span className="inline-flex rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-semibold text-blue-700">
                          Findings Comparison
                        </span>
                        <p className="mt-3 text-sm leading-relaxed text-slate-700">
                          {comparison.findingsComparison}
                        </p>
                      </Card>
                      <Card className="p-5">
                        <span className="inline-flex rounded-full bg-amber-50 px-2.5 py-0.5 text-xs font-semibold text-amber-800">
                          Limitations Analysis
                        </span>
                        <p className="mt-3 text-sm leading-relaxed text-slate-700">
                          {comparison.limitationsAnalysis}
                        </p>
                      </Card>
                    </div>
                  )}
                </div>
              )}

              {activeTab === 'gaps' && (
                <div className="space-y-6">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <h1 className="text-2xl font-bold text-slate-900">
                        Potential Research Gap Analysis
                      </h1>
                      <p className="mt-1 text-sm text-slate-600">
                        Candidate gaps synthesized via mock adapter (
                        <code className="rounded bg-slate-100 px-1 py-0.5 text-xs">
                          POST /api/research/gaps
                        </code>
                        ).
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => void refreshAnalysis(selectedDocIds)}
                      disabled={analysisLoading}
                      className="rounded-xl bg-purple-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-purple-700 disabled:opacity-60"
                    >
                      {analysisLoading ? 'Analyzing...' : 'Refresh Gap Analysis'}
                    </button>
                  </div>

                  {gapAnalysis && (
                    <>
                      <Alert variant="warning" message={gapAnalysis.summary} />

                      <div className="grid gap-4 lg:grid-cols-3">
                        {gapAnalysis.gaps.map((gap) => (
                          <Card key={gap.id} className="flex flex-col justify-between p-5">
                            <div>
                              <div className="flex items-center justify-between gap-2">
                                <span className="rounded-full bg-purple-50 px-2.5 py-0.5 text-xs font-semibold text-purple-700">
                                  {gap.category}
                                </span>
                                <span
                                  className={`rounded-full px-2 py-0.5 text-[11px] font-semibold uppercase ${
                                    gap.severity === 'high'
                                      ? 'bg-red-50 text-red-700'
                                      : 'bg-amber-50 text-amber-800'
                                  }`}
                                >
                                  {gap.severity}
                                </span>
                              </div>
                              <h2 className="mt-3 text-base font-semibold text-slate-900">
                                {gap.title}
                              </h2>
                              <p className="mt-2 text-xs leading-relaxed text-slate-600">
                                <strong>Observed evidence:</strong> {gap.evidence}
                              </p>
                            </div>
                            <p className="mt-4 rounded-xl bg-slate-50 p-3 text-xs leading-relaxed text-slate-700">
                              <strong>Opportunity:</strong> {gap.opportunity}
                            </p>
                          </Card>
                        ))}
                      </div>
                    </>
                  )}
                </div>
              )}

              {activeTab === 'survey' && (
                <div className="space-y-6">
                  <div className="flex flex-wrap items-end justify-between gap-3">
                    <div>
                      <h1 className="text-2xl font-bold text-slate-900">Literature Survey Table</h1>
                      <p className="mt-1 text-sm text-slate-600">
                        Structured matrix comparing authors, methods, datasets, key findings, and
                        limitations (mock preview).
                      </p>
                    </div>
                    <span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-medium text-amber-800 ring-1 ring-amber-200">
                      {comparison?.literatureSurvey.length || 0} Papers (Mock)
                    </span>
                  </div>

                  <DataTable
                    columns={surveyColumns}
                    rows={comparison?.literatureSurvey || []}
                    rowKey={(row) => row.documentId}
                    emptyMessage="Upload research papers to populate the literature survey matrix."
                  />
                </div>
              )}
            </>
          )}
        </main>
      </div>
    </div>
  );
}
