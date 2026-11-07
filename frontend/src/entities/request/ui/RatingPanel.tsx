import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { getRating, rateRequest } from '../../../shared/api'

const SCORES = [1, 2, 3, 4, 5] as const

function Stars({ score }: { score: number }) {
  return (
    <span aria-label={`${score} sur 5`} className="text-xl text-amber-500">
      {'★'.repeat(score)}
      <span className="text-slate-300">{'★'.repeat(5 - score)}</span>
    </span>
  )
}

/** Évaluation de satisfaction après la Remise (US-024). Rien ne s'affiche tant qu'il n'y a rien à montrer. */
export function RatingPanel({ requestId }: { requestId: number }) {
  const queryClient = useQueryClient()
  const key = ['rating', requestId]
  const state = useQuery({ queryKey: key, queryFn: () => getRating(requestId) })
  const [score, setScore] = useState<number | null>(null)
  const [comment, setComment] = useState('')
  const send = useMutation({
    mutationFn: () => rateRequest(requestId, score as number, comment),
    onSuccess: (updated) => queryClient.setQueryData(key, updated),
  })

  if (!state.data) return null
  const { rating, canRate } = state.data
  if (rating) {
    return (
      <section aria-label="Évaluation de satisfaction" className="space-y-1">
        <h3 className="text-sm font-semibold tracking-wide text-muted uppercase">Évaluation de l'étudiant</h3>
        <Stars score={rating.score} />
        {rating.comment && <p className="text-ink">« {rating.comment} »</p>}
      </section>
    )
  }
  if (!canRate) return null
  return (
    <section aria-label="Évaluation de satisfaction" className="space-y-3 rounded-lg bg-surface p-4">
      <h3 className="font-bold text-ink">Êtes-vous satisfait du traitement de votre demande ?</h3>
      <div role="radiogroup" aria-label="Note" className="flex gap-1">
        {SCORES.map((s) => (
          <button
            key={s}
            type="button"
            role="radio"
            aria-checked={score === s}
            aria-label={`${s} sur 5`}
            onClick={() => setScore(s)}
            className={`h-10 w-10 rounded-lg text-2xl focus:outline-none focus-visible:ring-2 focus-visible:ring-accent ${
              score !== null && s <= score ? 'text-amber-500' : 'text-slate-300'
            }`}
          >
            ★
          </button>
        ))}
      </div>
      <label htmlFor={`rating-comment-${requestId}`} className="block text-sm font-semibold text-ink">
        Commentaire (facultatif)
      </label>
      <textarea
        id={`rating-comment-${requestId}`}
        value={comment}
        maxLength={500}
        rows={2}
        onChange={(e) => setComment(e.target.value)}
        className="w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-ink focus:border-primary focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
      />
      <button
        type="button"
        disabled={score === null || send.isPending}
        onClick={() => send.mutate()}
        className="rounded-lg bg-primary px-5 py-2 font-semibold text-white hover:bg-primary-dark disabled:opacity-60"
      >
        Envoyer mon avis
      </button>
      {send.isError && (
        <p role="alert" className="rounded-lg bg-red-50 px-4 py-3 text-danger">
          {send.error.message}
        </p>
      )}
    </section>
  )
}
