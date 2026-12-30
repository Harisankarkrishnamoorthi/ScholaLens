import { UploadCloud } from 'lucide-react';
import { useRef, useState } from 'react';
import type { ChangeEvent, DragEvent } from 'react';
import { Alert } from '../ui/Alert';
import { Spinner } from '../ui/Spinner';

interface FileUploadProps {
  label: string;
  helperText?: string;
  accept?: string;
  maxSizeMb?: number;
  accent?: 'blue' | 'purple';
  onFileUpload: (file: File) => Promise<void>;
}

export function FileUpload({
  label,
  helperText = 'PDF, DOCX, TXT, or PPTX up to 20 MB (stored locally in Phase 1 mock mode)',
  accept = '.pdf,.docx,.doc,.txt,.pptx,.md',
  maxSizeMb = 20,
  accent = 'blue',
  onFileUpload,
}: FileUploadProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successName, setSuccessName] = useState<string | null>(null);

  const processFile = async (file: File | undefined) => {
    if (!file) return;
    setError(null);
    setSuccessName(null);

    if (file.size > maxSizeMb * 1024 * 1024) {
      setError(`"${file.name}" exceeds the ${maxSizeMb} MB limit.`);
      return;
    }

    setUploading(true);
    try {
      await onFileUpload(file);
      setSuccessName(file.name);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to upload file.');
    } finally {
      setUploading(false);
      if (inputRef.current) inputRef.current.value = '';
    }
  };

  const handleChange = (e: ChangeEvent<HTMLInputElement>) => {
    void processFile(e.target.files?.[0]);
  };

  const handleDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragging(false);
    void processFile(e.dataTransfer.files?.[0]);
  };

  const activeBorder =
    accent === 'blue'
      ? 'border-blue-500 bg-blue-50/50'
      : 'border-purple-500 bg-purple-50/50';
  const iconAccent =
    accent === 'blue' ? 'bg-blue-50 text-blue-600' : 'bg-purple-50 text-purple-600';

  return (
    <div className="space-y-3">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
        className={`flex flex-col items-center justify-center rounded-2xl border-2 border-dashed px-6 py-8 text-center transition ${
          dragging ? activeBorder : 'border-slate-300 bg-slate-50/60 hover:border-slate-400'
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept={accept}
          onChange={handleChange}
          className="hidden"
          aria-label={label}
        />

        <div className={`mb-3 flex h-12 w-12 items-center justify-center rounded-2xl ${iconAccent}`}>
          <UploadCloud className="h-6 w-6" />
        </div>

        <p className="text-sm font-semibold text-slate-900">{label}</p>
        <p className="mt-1 max-w-md text-xs text-slate-500">{helperText}</p>

        <div className="mt-4">
          {uploading ? (
            <Spinner size="sm" label="Registering document locally..." />
          ) : (
            <button
              type="button"
              onClick={() => inputRef.current?.click()}
              className={`rounded-xl px-4 py-2 text-sm font-semibold text-white shadow-sm transition ${
                accent === 'blue'
                  ? 'bg-blue-600 hover:bg-blue-700'
                  : 'bg-purple-600 hover:bg-purple-700'
              }`}
            >
              Choose File
            </button>
          )}
        </div>
      </div>

      {error && (
        <Alert variant="error" message={error} onDismiss={() => setError(null)} />
      )}
      {successName && (
        <Alert
          variant="success"
          message={`Added "${successName}" to your session (mock upload — backend processing comes in Phase 2).`}
          onDismiss={() => setSuccessName(null)}
        />
      )}
    </div>
  );
}
