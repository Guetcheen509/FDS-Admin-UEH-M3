import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { StatusBadge, statusLabel } from '../../../entities/request'
import { useShellSession } from '../../../entities/session'
import { getDashboard, type DashboardItem } from '../../../shared/api'
import { REFRESH_INTERVAL_MS } from '../../../shared/config'
import { formatDateTime } from '../../../shared/lib'
import { AppShell, Card } from '../../../shared/ui'

const STATUSES = ['soumise', 'recue', 'en_traitement', 'prete', 'remise', 'rejetee', 'annulee', 'expiree'] as const

/** Tableau de bord du service, pour l'agent et le responsable (US-020, PRD capacité 13). */
export function DashboardPage() {
  const shell = useShellSession('/tableau-de-bord')
  const board = useQuery({ queryKey: ['dashboard'], queryFn: () => getDashboard(), refetchInterval: REFRESH_INTERVAL_MS })

  return (
    <AppShell title="Tableau de bord" {...shell}>
      {board.isError && (
        <p role="alert" className="rounded-lg bg-white px-4 py-3 text-danger">
          Impossible de charger le tableau de bord. Réessayez dans un instant.
        </p>
      )}
      {!board.data && !board.isError && <p className="rounded-lg bg-white px-4 py-3 text-muted">Chargement…</p>}
      {board.data && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <Figure label="Demandes au total" value={board.data.total} />
            <Figure label="Soumises ces 7 derniers jours" value={board.data.last7Days} />
            <Figure label="Soumises ces 30 derniers jours" value={board.data.last30Days} />
            <Figure
              label="Délai moyen jusqu'à « Prête »"
              value={board.data.averageDaysToReady === null ? '—' : `${board.data.averageDaysToReady.toLocaleString('fr-FR')} j`}
            />
          </div>
          <Card>
            <h2 className="mb-4 text-lg font-bold text-ink">Répartition par statut</h2>
            <ul className="grid gap-2 sm:grid-cols-2 xl:grid-cols-4" aria-label="Répartition par statut">
              {STATUSES.map((s) => (
                <li key={s} className="flex items-center justify-between rounded-lg bg-surface px-4 py-3">
                  <StatusBadge status={s} />
                  <span className="text-xl font-bold text-ink" aria-label={`${statusLabel(s)} : ${board.data.byStatus[s] ?? 0}`}>
                    {board.data.byStatus[s] ?? 0}
                  </span>
                </li>
              ))}
            </ul>
          </Card>
          <Watchlist
            title="Demandes bloquées"
            hint="Reçues ou en traitement, délai du type dépassé."
            empty="Aucune demande bloquée."
            items={board.data.blocked}
            dateLabel="Échéance dépassée le"
          />
          <Watchlist
            title="À prendre en charge"
            hint="Soumises qui expirent dans moins de 48 h si personne n'en accuse réception."
            empty="Aucune demande sur le point d'expirer."
            items={board.data.toTake}
            dateLabel="Expire le"
          />
        </div>
      )}
    </AppShell>
  )
}

function Figure({ label, value }: { label: string; value: number | string }) {
  return (
    <Card>
      <p className="text-sm font-semibold tracking-wide text-muted uppercase">{label}</p>
      <p className="mt-2 text-3xl font-bold text-ink">{value}</p>
    </Card>
  )
}

function Watchlist({ title, hint, empty, items, dateLabel }: { title: string; hint: string; empty: string; items: DashboardItem[]; dateLabel: string }) {
  return (
    <Card>
      <h2 className="text-lg font-bold text-ink">
        {title} ({items.length})
      </h2>
      <p className="mb-4 text-sm text-muted">{hint}</p>
      {items.length === 0 ? (
        <p className="text-muted">{empty}</p>
      ) : (
        <ul className="space-y-2">
          {items.map((item) => (
            <li key={item.id} className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-surface px-4 py-3">
              <span className="text-ink">
                <span className="font-mono font-bold">{item.ticket}</span> — {item.studentName} · {item.documentType}
              </span>
              <span className="flex items-center gap-3 text-sm text-muted">
                <StatusBadge status={item.status} />
                {dateLabel} {formatDateTime(item.expectedExpiryAt)}
              </span>
            </li>
          ))}
        </ul>
      )}
      {items.length > 0 && (
        <Link to="/agent" className="mt-4 inline-block font-semibold text-primary underline-offset-2 hover:underline">
          Ouvrir la file de demandes
        </Link>
      )}
    </Card>
  )
}
