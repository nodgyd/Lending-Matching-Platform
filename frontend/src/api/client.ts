/**
 * API client: shared fetch config, error handling, and typed request helpers.
 */

const API_BASE = '/api/v1'

/** Validation error item from FastAPI (e.g. 422). */
interface ValidationErrorItem {
  loc?: unknown
  msg?: string
}

/** Error response body (detail may be string or validation array). */
interface ErrorBody {
  detail?: string | ValidationErrorItem[]
}

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly body?: unknown
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

function parseJson<T>(text: string): T {
  try {
    return JSON.parse(text) as T
  } catch {
    return text as T
  }
}

function errorMessage(body: ErrorBody, fallback: string): string {
  const detail = body.detail
  if (Array.isArray(detail)) {
    return detail.map((e) => (e.msg ?? JSON.stringify(e)).replace(/^/gm, '• ')).join('\n')
  }
  return typeof detail === 'string' ? detail : fallback
}

async function handleResponse<T>(res: Response): Promise<T> {
  const text = await res.text()
  const isJson = res.headers.get('content-type')?.includes('application/json')

  if (!res.ok) {
    const body: ErrorBody = isJson ? parseJson<ErrorBody>(text) : { detail: text }
    throw new ApiError(errorMessage(body, res.statusText), res.status, body)
  }

  return isJson ? parseJson<T>(text) : (text as T)
}

function request(method: string, path: string, body?: unknown): Promise<Response> {
  const init: RequestInit = { method }
  if (body !== undefined) {
    init.headers = { 'Content-Type': 'application/json' }
    init.body = JSON.stringify(body)
  }
  return fetch(`${API_BASE}${path}`, init)
}

/** Typed API helpers. All paths are relative to /api/v1. */
export const api = {
  get: <T>(path: string) => request('GET', path).then((r) => handleResponse<T>(r)),

  post: <T>(path: string, body: unknown) =>
    request('POST', path, body).then((r) => handleResponse<T>(r)),

  patch: <T>(path: string, body: unknown) =>
    request('PATCH', path, body).then((r) => handleResponse<T>(r)),

  delete: (path: string) => request('DELETE', path).then((r) => handleResponse<void>(r)),
}
