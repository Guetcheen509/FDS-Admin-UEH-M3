import { config } from '../config'
import { joinUrl } from '../lib'

/** Erreur renvoyée par l'API ; `message` est lisible par l'utilisateur. */
export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

const GENERIC_MESSAGE = "Le service n'a pas pu traiter la demande. Réessayez dans un instant."

/** L'API renvoie `{ detail: "message en français" }` pour ses refus métier. */
async function readError(response: Response): Promise<ApiError> {
  try {
    const body: unknown = await response.json()
    const detail = (body as { detail?: unknown }).detail
    return new ApiError(response.status, typeof detail === 'string' ? detail : GENERIC_MESSAGE)
  } catch {
    return new ApiError(response.status, GENERIC_MESSAGE)
  }
}

function url(path: string): string {
  return joinUrl(config.apiUrl, joinUrl('/api/v1', path))
}

/** Client HTTP mince : toute requête vers l'API passe par ici. */
export async function apiGet<T>(path: string, fetchImpl: typeof fetch = fetch): Promise<T> {
  const response = await fetchImpl(url(path))
  if (!response.ok) throw await readError(response)
  return (await response.json()) as T
}

async function sendJson<T>(method: string, path: string, body: unknown, fetchImpl: typeof fetch): Promise<T> {
  const response = await fetchImpl(url(path), {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!response.ok) throw await readError(response)
  return (await response.json()) as T
}

export async function apiPost<T>(path: string, body: unknown, fetchImpl: typeof fetch = fetch): Promise<T> {
  return sendJson<T>('POST', path, body, fetchImpl)
}

export async function apiPatch<T>(path: string, body: unknown, fetchImpl: typeof fetch = fetch): Promise<T> {
  return sendJson<T>('PATCH', path, body, fetchImpl)
}

