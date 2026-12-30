import { API_CONFIG, buildApiUrl } from '../config/apiConfig';

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

function getOrCreateGuestSessionId(): string {
  const key = 'scholalens_guest_session_id';
  let existing = localStorage.getItem(key);
  if (!existing) {
    existing = `guest-${Math.random().toString(36).slice(2, 12)}`;
    localStorage.setItem(key, existing);
  }
  return existing;
}

export async function httpRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), API_CONFIG.timeoutMs);

  const token = localStorage.getItem('scholalens_demo_token');
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }
  headers.set('X-Guest-Session-Id', getOrCreateGuestSessionId());

  try {
    const response = await fetch(buildApiUrl(endpoint), {
      ...options,
      headers,
      signal: controller.signal,
    });

    if (!response.ok) {
      const errorText = await response.text().catch(() => 'Request failed');
      throw new ApiError(errorText || `HTTP ${response.status}`, response.status);
    }

    return (await response.json()) as T;
  } catch (err) {
    if (err instanceof ApiError) throw err;
    if (err instanceof DOMException && err.name === 'AbortError') {
      throw new ApiError('Request timed out. Please try again.', 408);
    }
    throw new ApiError(
      err instanceof Error ? err.message : 'Unable to reach the backend server.',
      0
    );
  } finally {
    clearTimeout(timeout);
  }
}
