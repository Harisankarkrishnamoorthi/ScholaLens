import { Layers, Menu } from 'lucide-react';
import { Link } from 'react-router-dom';
import type { ReactNode } from 'react';
import { API_CONFIG } from '../../config/apiConfig';

interface NavbarProps {
  title?: string;
  modeBadge?: { label: string; tone: 'blue' | 'purple' };
  onMenuClick?: () => void;
  rightActions?: ReactNode;
}

export function BrandLogo({ compact = false }: { compact?: boolean }) {
  return (
    <Link to="/" className="inline-flex items-center gap-2.5 focus:outline-none">
      <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-blue-600 to-purple-600 text-white shadow-sm">
        <Layers className="h-5 w-5" />
      </span>
      <span className="flex flex-col leading-tight">
        <span className="text-base font-bold tracking-tight text-slate-900">
          Schola<span className="text-purple-600">Lens</span>
        </span>
        {!compact && (
          <span className="hidden text-[11px] font-medium text-slate-500 sm:block">
            Multi-Document Intelligence
          </span>
        )}
      </span>
    </Link>
  );
}

export function Navbar({ title, modeBadge, onMenuClick, rightActions }: NavbarProps) {
  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-4 border-b border-slate-200 bg-white/95 px-4 backdrop-blur sm:px-6">
      <div className="flex min-w-0 items-center gap-3">
        {onMenuClick && (
          <button
            type="button"
            onClick={onMenuClick}
            className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 text-slate-600 transition hover:bg-slate-50 lg:hidden"
            aria-label="Open navigation menu"
          >
            <Menu className="h-5 w-5" />
          </button>
        )}
        <BrandLogo compact={Boolean(title)} />
        {title && (
          <div className="hidden items-center gap-2 border-l border-slate-200 pl-3 md:flex">
            <span className="truncate text-sm font-semibold text-slate-800">{title}</span>
          </div>
        )}
        {modeBadge && (
          <span
            className={`hidden rounded-full px-2.5 py-0.5 text-xs font-semibold sm:inline-flex ${
              modeBadge.tone === 'blue'
                ? 'bg-blue-50 text-blue-700 ring-1 ring-blue-200'
                : 'bg-purple-50 text-purple-700 ring-1 ring-purple-200'
            }`}
          >
            {modeBadge.label}
          </span>
        )}
      </div>

      <div className="flex items-center gap-2.5">
        {API_CONFIG.useMockApi && (
          <span className="hidden rounded-full border border-amber-200 bg-amber-50 px-2.5 py-0.5 text-xs font-medium text-amber-800 md:inline-flex">
            Mock Data Mode (Phase 1)
          </span>
        )}
        {rightActions}
      </div>
    </header>
  );
}
