import { apiGet, apiPost } from './http'

// Évaluation de satisfaction (US-024).

type RatingStateDto = { rating: { score: number; comment: string | null; created_at: string } | null; can_rate: boolean }

export type Rating = { score: number; comment: string | null; createdAt: Date }
export type RatingState = { rating: Rating | null; canRate: boolean }

export function toRatingState(dto: RatingStateDto): RatingState {
  return {
    canRate: dto.can_rate,
    rating: dto.rating ? { score: dto.rating.score, comment: dto.rating.comment, createdAt: new Date(dto.rating.created_at) } : null,
  }
}

export async function getRating(requestId: number, fetchImpl: typeof fetch = fetch): Promise<RatingState> {
  return toRatingState(await apiGet<RatingStateDto>(`/requests/${requestId}/rating`, fetchImpl))
}

export async function rateRequest(requestId: number, score: number, comment: string, fetchImpl: typeof fetch = fetch): Promise<RatingState> {
  return toRatingState(await apiPost<RatingStateDto>(`/requests/${requestId}/rating`, { score, comment: comment.trim() || null }, fetchImpl))
}
