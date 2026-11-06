import { apiGet } from './http'

/** Forme renvoyée par le serveur : ne quitte jamais ce segment. */
type HealthDto = { status: string }

export type ApiHealth = { available: boolean }

export function toApiHealth(dto: HealthDto): ApiHealth {
  return { available: dto.status === 'ok' }
}

export async function getApiHealth(fetchImpl: typeof fetch = fetch): Promise<ApiHealth> {
  return toApiHealth(await apiGet<HealthDto>('/health', fetchImpl))
}
