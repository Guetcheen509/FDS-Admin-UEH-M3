import type { StatusChange } from '../../../shared/api'
import { formatShortDate } from '../../../shared/lib'
import { TIMELINE_STEPS, statusLabel } from '../model/status'

/** Frise des cinq étapes (maquette A.3) : faite, en cours ou à venir — écrit en toutes lettres. */
export function StatusTimeline({ status, history }: { status: string; history: StatusChange[] }) {
  const currentIndex = TIMELINE_STEPS.indexOf(status as (typeof TIMELINE_STEPS)[number])
  return (
    <ol className="grid grid-cols-5 gap-2" aria-label="Étapes de la demande">
      {TIMELINE_STEPS.map((step, index) => {
        const reachedAt = history.find((h) => h.newStatus === step)?.changedAt
        // La dernière étape (Remise) atteinte est faite, pas « en cours » : la demande est close.
        const done = index < currentIndex || (index === currentIndex && index === TIMELINE_STEPS.length - 1)
        const state = done ? 'faite' : index === currentIndex ? 'en cours' : 'à venir'
        return (
          <li key={step} className="flex flex-col items-center text-center">
            <span
              aria-hidden="true"
              className={`flex h-9 w-9 items-center justify-center rounded-full text-sm font-bold text-white ${
                state === 'faite' ? 'bg-success' : state === 'en cours' ? 'bg-primary' : 'bg-slate-300'
              }`}
            >
              {state === 'faite' ? '✓' : state === 'en cours' ? '•' : ''}
            </span>
            <span className={`mt-2 text-sm font-semibold ${state === 'à venir' ? 'text-muted' : 'text-ink'}`}>
              {statusLabel(step)}
            </span>
            <span className="text-xs text-muted">
              {reachedAt ? formatShortDate(reachedAt) : 'à venir'}
              <span className="sr-only"> — étape {state}</span>
            </span>
          </li>
        )
      })}
    </ol>
  )
}
