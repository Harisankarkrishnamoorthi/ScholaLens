import { MessageSquare, Plus, X } from 'lucide-react';
import type { ReactNode } from 'react';
import type { ChatSession } from '../../types';

export interface SidebarNavItem {
  id: string;
  label: string;
  icon: ReactNode;
  badge?: string | number;
}

interface SidebarProps {
  accent: 'blue' | 'purple';
  open: boolean;
  onClose: () => void;
  navItems: SidebarNavItem[];
  activeTab: string;
  onSelectTab: (id: string) => void;
  onNewChat: () => void;
  sessions: ChatSession[];
  activeSessionId: string;
  onSelectSession: (id: string) => void;
  footer?: ReactNode;
}

export function Sidebar({
  accent,
  open,
  onClose,
  navItems,
  activeTab,
  onSelectTab,
  onNewChat,
  sessions,
  activeSessionId,
  onSelectSession,
  footer,
}: SidebarProps) {
  const accentBtn =
    accent === 'blue'
      ? 'bg-blue-600 hover:bg-blue-700 focus:ring-blue-200'
      : 'bg-purple-600 hover:bg-purple-700 focus:ring-purple-200';
  const activeNav =
    accent === 'blue'
      ? 'bg-blue-50 text-blue-700 font-semibold'
      : 'bg-purple-50 text-purple-700 font-semibold';

  const content = (
    <div className="flex h-full flex-col bg-slate-50/70">
      <div className="flex items-center justify-between border-b border-slate-200 px-4 py-3 lg:hidden">
        <span className="text-sm font-semibold text-slate-900">Workspace Menu</span>
        <button
          type="button"
          onClick={onClose}
          className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-200/70"
          aria-label="Close sidebar"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <div className="p-4">
        <button
          type="button"
          onClick={() => {
            onNewChat();
            onClose();
          }}
          className={`flex w-full items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition focus:outline-none focus:ring-2 ${accentBtn}`}
        >
          <Plus className="h-4 w-4" />
          New Chat
        </button>
      </div>

      <nav className="space-y-1 px-3" aria-label="Workspace sections">
        <p className="px-2 pb-1 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
          Workspace
        </p>
        {navItems.map((item) => {
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => {
                onSelectTab(item.id);
                onClose();
              }}
              className={`flex w-full items-center justify-between gap-2 rounded-xl px-3 py-2 text-left text-sm transition ${
                isActive ? activeNav : 'text-slate-700 hover:bg-slate-100'
              }`}
            >
              <span className="flex min-w-0 items-center gap-2.5">
                <span className="shrink-0">{item.icon}</span>
                <span className="truncate">{item.label}</span>
              </span>
              {item.badge !== undefined && (
                <span className="rounded-full bg-white px-2 py-0.5 text-xs font-medium text-slate-600 ring-1 ring-slate-200">
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}
      </nav>

      <div className="mt-5 flex-1 overflow-y-auto px-3 pb-4 scrollbar-thin">
        <p className="px-2 pb-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
          Chat History
        </p>
        <div className="space-y-1">
          {sessions.map((session) => {
            const isSelected = session.id === activeSessionId && activeTab === 'chat';
            return (
              <button
                key={session.id}
                type="button"
                onClick={() => {
                  onSelectSession(session.id);
                  onSelectTab('chat');
                  onClose();
                }}
                className={`flex w-full items-center gap-2 rounded-lg px-2.5 py-2 text-left text-xs transition ${
                  isSelected
                    ? 'bg-white font-semibold text-slate-900 shadow-xs ring-1 ring-slate-200'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                <MessageSquare className="h-3.5 w-3.5 shrink-0 text-slate-400" />
                <span className="truncate">{session.title}</span>
              </button>
            );
          })}
        </div>
      </div>

      {footer && (
        <div className="border-t border-slate-200 p-4 text-xs text-slate-600">
          {footer}
        </div>
      )}
    </div>
  );

  return (
    <>
      <aside className="hidden w-72 shrink-0 border-r border-slate-200 lg:block">
        {content}
      </aside>

      {open && (
        <div className="fixed inset-0 z-40 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs"
            onClick={onClose}
            aria-hidden="true"
          />
          <aside className="relative z-50 h-full w-72 max-w-[85vw] border-r border-slate-200 bg-white shadow-xl">
            {content}
          </aside>
        </div>
      )}
    </>
  );
}
