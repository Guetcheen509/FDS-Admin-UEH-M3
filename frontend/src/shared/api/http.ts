import { config } from '../config'
import { joinUrl } from '../lib'
import { clearToken, getToken } from './token'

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
  // Session absente ou expirée : le jeton ne sert plus à rien.
  if (response.status === 401) clearToken()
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

/** En-tête d'authentification, si une session est ouverte (ADR-012). */
function authHeaders(): Record<string, string> {
  const token = getToken()
  return token ? { Authorization: `Bearer ${token}` } : {}
}

/** Client HTTP mince : toute requête vers l'API passe par ici. */
export async function apiGet<T>(path: string, fetchImpl: typeof fetch = fetch): Promise<T> {
  const headers = authHeaders()
  const response = await (Object.keys(headers).length ? fetchImpl(url(path), { headers }) : fetchImpl(url(path)))
  if (!response.ok) throw await readError(response)
  return (await response.json()) as T
}

async function sendJson<T>(method: string, path: string, body: unknown, fetchImpl: typeof fetch): Promise<T> {
  const response = await fetchImpl(url(path), {
    method,
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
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

/** Envoi `multipart/form-data` : le navigateur pose lui-même l'en-tête et sa frontière. */
export async function apiPostForm<T>(path: string, form: FormData, fetchImpl: typeof fetch = fetch): Promise<T> {
  const response = await fetchImpl(url(path), { method: 'POST', headers: authHeaders(), body: form })
  if (!response.ok) throw await readError(response)
  return (await response.json()) as T
}

/** Un fichier protégé : le jeton est envoyé, le contenu revient en Blob. */
export async function apiGetBlob(path: string, fetchImpl: typeof fetch = fetch): Promise<Blob> {
  const response = await fetchImpl(url(path), { headers: authHeaders() })
  if (!response.ok) throw await readError(response)
  return response.blob()
}

export async function apiPatchForm<T>(path: string, form: FormData, fetchImpl: typeof fetch = fetch): Promise<T> {
  const response = await fetchImpl(url(path), { method: 'PATCH', headers: authHeaders(), body: form })
  if (!response.ok) throw await readError(response)
  return (await response.json()) as T
}
