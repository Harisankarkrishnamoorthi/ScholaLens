import { CheckCircle2, FileText, Trash2 } from 'lucide-react';
import type { DocumentItem } from '../../types';
import { Card } from '../ui/Card';

interface DocumentCardProps {
  document: DocumentItem;
  accent?: 'blue' | 'purple';
  selected?: boolean;
  onSelect?: () => void;
  onRemove?: () => void;
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function DocumentCard({
  document,
  accent = 'blue',
  selected = false,
  onSelect,
  onRemove,
}: DocumentCardProps) {
  const accentRing =
    accent === 'blue'
      ? 'border-blue-400 ring-2 ring-blue-100'
      : 'border-purple-400 ring-2 ring-purple-100';
  const iconTone =
    accent === 'blue' ? 'bg-blue-50 text-blue-600' : 'bg-purple-50 text-purple-600';

  return (
    <Card
      className={`p-4 transition ${
        selected ? accentRing : 'hover:border-slate-300'
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex min-w-0 items-start gap-3">
          <div className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl ${iconTone}`}>
            <FileText className="h-5 w-5" />
          </div>
          <div className="min-w-0">
            <h3 className="truncate text-sm font-semibold text-slate-900" title={document.name}>
              {document.name}
            </h3>
            <p className="mt-0.5 text-xs text-slate-500">
              {document.fileType} · {formatBytes(document.sizeBytes)} · {document.pageCount} pages
            </p>
            {document.authors && (
              <p className="mt-1 truncate text-xs text-slate-600">
                {document.authors} {document.year ? `(${document.year})` : ''}
              </p>
            )}
          </div>
        </div>

        <span
          className={`inline-flex shrink-0 items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-medium ring-1 ${
            document.status === 'indexed'
              ? 'bg-emerald-50 text-emerald-700 ring-emerald-200'
              : document.status === 'failed'
                ? 'bg-red-50 text-red-700 ring-red-200'
                : 'bg-amber-50 text-amber-700 ring-amber-200'
          }`}
        >
          <CheckCircle2 className="h-3 w-3" />
          {document.status === 'indexed'
            ? 'Indexed'
            : document.status === 'failed'
              ? 'Extraction Failed'
              : 'Processing'}
        </span>
      </div>

      <p className="mt-3 line-clamp-2 text-xs leading-relaxed text-slate-600">
        {document.summary || 'No summary extracted yet.'}
      </p>

      <div className="mt-3 flex items-center justify-between gap-2 border-t border-slate-100 pt-3">
        {onSelect ? (
          <button
            type="button"
            onClick={onSelect}
            className={`text-xs font-semibold transition ${
              selected
                ? accent === 'blue'
                  ? 'text-blue-700'
                  : 'text-purple-700'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            {selected ? 'Selected for Chat' : 'Use in Chat'}
          </button>
        ) : (
          <span className="text-[11px] text-slate-400">
            {new Date(document.uploadedAt).toLocaleDateString()}
          </span>
        )}
        {onRemove && (
          <button
            type="button"
            onClick={onRemove}
            className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-xs font-medium text-slate-500 transition hover:bg-red-50 hover:text-red-600"
            aria-label={`Remove ${document.name}`}
          >
            <Trash2 className="h-3.5 w-3.5" />
            Remove
          </button>
        )}
      </div>
    </Card>
  );
}
