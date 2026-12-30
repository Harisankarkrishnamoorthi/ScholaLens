import { Bot, FileText, User } from 'lucide-react';
import type { ChatMessage } from '../../types';

interface MessageBubbleProps {
  message: ChatMessage;
  accent?: 'blue' | 'purple';
}

export function MessageBubble({ message, accent = 'blue' }: MessageBubbleProps) {
  const isUser = message.role === 'user';
  const userBg =
    accent === 'blue' ? 'bg-blue-600 text-white' : 'bg-purple-600 text-white';

  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
      <div
        className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full ${
          isUser
            ? accent === 'blue'
              ? 'bg-blue-100 text-blue-700'
              : 'bg-purple-100 text-purple-700'
            : 'bg-slate-100 text-slate-700'
        }`}
        aria-hidden="true"
      >
        {isUser ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
      </div>

      <div className={`max-w-[82%] space-y-1.5 sm:max-w-[75%] ${isUser ? 'items-end' : 'items-start'}`}>
        <div
          className={`rounded-2xl px-4 py-3 text-sm leading-relaxed shadow-xs ${
            isUser
              ? `${userBg} rounded-tr-sm`
              : 'rounded-tl-sm border border-slate-200 bg-white text-slate-800'
          }`}
        >
          <p className="whitespace-pre-wrap">{message.content}</p>
        </div>

        <div className={`flex flex-wrap items-center gap-2 px-1 text-[11px] text-slate-500 ${isUser ? 'justify-end' : 'justify-start'}`}>
          <span>{message.timestamp}</span>
          {message.isMock && (
            <span className="rounded bg-amber-50 px-1.5 py-0.5 font-medium text-amber-700 ring-1 ring-amber-200">
              Mock Reply
            </span>
          )}
        </div>

        {message.citations && message.citations.length > 0 && (
          <div className="flex flex-wrap gap-1.5 pt-0.5">
            {message.citations.map((citation) => (
              <span
                key={citation}
                className="inline-flex items-center gap-1 rounded-md border border-slate-200 bg-slate-50 px-2 py-0.5 text-[11px] font-medium text-slate-600"
              >
                <FileText className="h-3 w-3 text-slate-400" />
                {citation}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
