import { Send, Sparkles } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import type { FormEvent, KeyboardEvent } from 'react';
import { API_CONFIG } from '../../config/apiConfig';
import type { ChatMessage, DocumentItem } from '../../types';
import { Spinner } from '../ui/Spinner';
import { MessageBubble } from './MessageBubble';

interface ChatInterfaceProps {
  title: string;
  subtitle: string;
  accent: 'blue' | 'purple';
  messages: ChatMessage[];
  documents: DocumentItem[];
  selectedDocIds: string[];
  onToggleDoc: (docId: string) => void;
  onSendMessage: (text: string) => Promise<void>;
  isLoading: boolean;
  quickPrompts: string[];
}

export function ChatInterface({
  title,
  subtitle,
  accent,
  messages,
  documents,
  selectedDocIds,
  onToggleDoc,
  onSendMessage,
  isLoading,
  quickPrompts,
}: ChatInterfaceProps) {
  const [input, setInput] = useState('');
  const endRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const submit = async () => {
    const trimmed = input.trim();
    if (!trimmed || isLoading) return;
    setInput('');
    await onSendMessage(trimmed);
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    void submit();
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      void submit();
    }
  };

  const buttonClass =
    accent === 'blue'
      ? 'bg-blue-600 hover:bg-blue-700 focus:ring-blue-200'
      : 'bg-purple-600 hover:bg-purple-700 focus:ring-purple-200';
  const chipSelectedClass =
    accent === 'blue'
      ? 'border-blue-300 bg-blue-50 text-blue-700'
      : 'border-purple-300 bg-purple-50 text-purple-700';

  return (
    <div className="flex h-[calc(100vh-11rem)] min-h-[480px] flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
      <div className="border-b border-slate-200 px-5 py-3.5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-slate-900">{title}</h2>
            <p className="text-xs text-slate-500">{subtitle}</p>
          </div>
          <span
            className={`rounded-full px-2.5 py-0.5 text-[11px] font-medium ring-1 ${
              API_CONFIG.useMockApi
                ? 'bg-amber-50 text-amber-700 ring-amber-200'
                : 'bg-emerald-50 text-emerald-700 ring-emerald-200'
            }`}
          >
            {API_CONFIG.useMockApi ? 'Simulated AI Replies' : 'Grounded RAG API'}
          </span>
        </div>

        {documents.length > 0 && (
          <div className="mt-3 flex flex-wrap items-center gap-1.5">
            <span className="mr-1 text-[11px] font-medium text-slate-500">Context:</span>
            {documents.map((doc) => {
              const selected = selectedDocIds.includes(doc.id);
              return (
                <button
                  key={doc.id}
                  type="button"
                  onClick={() => onToggleDoc(doc.id)}
                  className={`max-w-[200px] truncate rounded-full border px-2.5 py-1 text-[11px] font-medium transition ${
                    selected
                      ? chipSelectedClass
                      : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300'
                  }`}
                  title={doc.name}
                >
                  {doc.name}
                </button>
              );
            })}
          </div>
        )}
      </div>

      <div className="flex-1 space-y-5 overflow-y-auto bg-slate-50/40 px-4 py-5 sm:px-6 scrollbar-thin">
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center text-center">
            <div
              className={`mb-4 flex h-12 w-12 items-center justify-center rounded-2xl ${
                accent === 'blue' ? 'bg-blue-50 text-blue-600' : 'bg-purple-50 text-purple-600'
              }`}
            >
              <Sparkles className="h-6 w-6" />
            </div>
            <h3 className="text-base font-semibold text-slate-900">Start a new conversation</h3>
            <p className="mt-1 max-w-md text-sm text-slate-500">
              {API_CONFIG.useMockApi
                ? 'Select documents above and ask a question. Phase 1 returns clearly labeled mock responses.'
                : 'Select uploaded documents above and ask a question grounded in your files with citations.'}
            </p>
            <div className="mt-5 flex max-w-xl flex-wrap justify-center gap-2">
              {quickPrompts.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => void onSendMessage(prompt)}
                  className="rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-medium text-slate-700 shadow-xs transition hover:border-slate-300 hover:bg-slate-50"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((msg) => <MessageBubble key={msg.id} message={msg} accent={accent} />)
        )}

        {isLoading && (
          <div className="pl-11">
            <Spinner
              size="sm"
              label={API_CONFIG.useMockApi ? 'Generating mock response...' : 'Searching documents...'}
            />
          </div>
        )}
        <div ref={endRef} />
      </div>

      <form onSubmit={handleSubmit} className="border-t border-slate-200 bg-white p-3 sm:p-4">
        <div className="flex items-end gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            rows={1}
            placeholder="Ask about your documents..."
            className="max-h-32 min-h-[44px] flex-1 resize-none rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm leading-5 text-slate-900 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
          />
          <button
            type="submit"
            disabled={!input.trim() || isLoading}
            className={`inline-flex h-11 shrink-0 items-center justify-center gap-2 rounded-xl px-4 text-sm font-semibold text-white transition focus:outline-none focus:ring-2 disabled:cursor-not-allowed disabled:opacity-50 ${buttonClass}`}
            aria-label="Send message"
          >
            <Send className="h-4 w-4" />
            <span className="hidden sm:inline">Send</span>
          </button>
        </div>
      </form>
    </div>
  );
}
