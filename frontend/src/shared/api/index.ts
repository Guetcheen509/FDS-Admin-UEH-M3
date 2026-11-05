import { config } from '../config'
import { joinUrl } from '../lib'

/** Client HTTP mince : toute requête vers l'API passe par ici. */
export async function apiGet<T>(path: string, fetchImpl: typeof fetch = fetch): Promise<T> {
  const response = await fetchImpl(joinUrl(config.apiUrl, joinUrl('/api/v1', path)))
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`)
  }
  return (await response.json()) as T
}

// --- Santé de l'API ---

/** Forme renvoyée par le serveur : ne quitte jamais ce segment. */
type HealthDto = { status: string }

export type ApiHealth = { available: boolean }

export function toApiHealth(dto: HealthDto): ApiHealth {
  return { available: dto.status === 'ok' }
}

export async function getApiHealth(fetchImpl: typeof fetch = fetch): Promise<ApiHealth> {
  return toApiHealth(await apiGet<HealthDto>('/health', fetchImpl))
}
