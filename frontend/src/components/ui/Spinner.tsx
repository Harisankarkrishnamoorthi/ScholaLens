import { Loader2 } from 'lucide-react';

interface SpinnerProps {
  label?: string;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

const SIZE_MAP = {
  sm: 'h-4 w-4',
  md: 'h-5 w-5',
  lg: 'h-8 w-8',
};

export function Spinner({ label, size = 'md', className = '' }: SpinnerProps) {
  return (
    <div
      className={`inline-flex items-center gap-2 text-slate-600 ${className}`}
      role="status"
      aria-live="polite"
    >
      <Loader2 className={`${SIZE_MAP[size]} animate-spin text-blue-600`} />
      {label && <span className="text-sm font-medium">{label}</span>}
    </div>
  );
}
