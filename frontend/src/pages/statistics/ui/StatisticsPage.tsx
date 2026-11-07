import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { StatusBadge, statusLabel } from '../../../entities/request'
import { useShellSession } from '../../../entities/session'
import { getDocumentTypes, getStatistics, getStatisticsReport, type StatisticsFilters } from '../../../shared/api'
import { AppShell, Card } from '../../../shared/ui'

const STATUSES = ['soumise', 'recue', 'en_traitement', 'prete', 'remise', 'rejetee', 'annulee', 'expiree'] as const
const FIELD = 'w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-ink focus:outline-none focus-visible:ring-2 focus-visible:ring-accent'

function decimal(value: number | null, unit: string): string {
  return value === null ? '—' : `${value.toLocaleString('fr-FR')} ${unit}`
}

/** Statistiques et rapport CSV du responsable administratif (US-025, PRD capacité 18). */
export function StatisticsPage() {
  const shell = useShellSession('/statistiques')
  const [filters, setFilters] = useState<StatisticsFilters>({})
  const [reportError, setReportError] = useState<string | null>(null)
  const types = useQuery({ queryKey: ['document-types'], queryFn: () => getDocumentTypes() })
  const stats = useQuery({ queryKey: ['statistics', filters], queryFn: () => getStatistics(filters) })
  const set = (patch: StatisticsFilters) => setFilters({ ...filters, ...patch })

  async function download() {
    setReportError(null)
    try {
      const blob = await getStatisticsReport(filters)
      const link = document.createElement('a')
      link.href = URL.createObjectURL(blob)
      link.download = `statistiques-fds-admin-${filters.from || 'debut'}-${filters.to || 'aujourdhui'}.csv`
      link.click()
      URL.revokeObjectURL(link.href)
    } catch (e) {
      setReportError(e instanceof Error ? e.message : 'Impossible de préparer le rapport.')
    }
  }

  return (
    <AppShell title="Statistiques" {...shell}>
      <div className="space-y-6">
        <Card>
          <form className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-end" aria-label="Période et type" onSubmit={(e) => e.preventDefault()}>
            <label className="flex w-full flex-col gap-1 text-sm font-semibold text-ink sm:w-auto">
              Du
              <input type="date" className={FIELD} value={filters.from ?? ''} onChange={(e) => set({ from: e.target.value })} />
            </label>
            <label className="flex w-full flex-col gap-1 text-sm font-semibold text-ink sm:w-auto">
              Au
              <input type="date" className={FIELD} value={filters.to ?? ''} onChange={(e) => set({ to: e.target.value })} />
            </label>
            <label className="flex w-full flex-col gap-1 text-sm font-semibold text-ink sm:w-auto">
              Type de document
              <select className={FIELD} value={filters.typeId ?? ''} onChange={(e) => set({ typeId: e.target.value ? Number(e.target.value) : null })}>
                <option value="">Tous les types</option>
                {(types.data ?? []).map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.label}
                  </option>
                ))}
              </select>
            </label>
            <button type="button" onClick={() => void download()} className="w-full rounded-lg bg-primary px-4 py-2 font-semibold text-white hover:bg-primary-dark sm:w-auto">
              Télécharger le rapport (CSV)
            </button>
          </form>
          {reportError && (
            <p role="alert" className="mt-3 text-danger">
              {reportError}
            </p>
          )}
        </Card>
        {stats.isError && (
          <p role="alert" className="rounded-lg bg-white px-4 py-3 text-danger">
            {stats.error.message}
          </p>
        )}
        {stats.data && (
          <>
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              <Figure label="Demandes" value={String(stats.data.total)} />
              <Figure label="Délai moyen jusqu'à « Prête »" value={decimal(stats.data.averageDaysToReady, 'j')} />
              <Figure label="Demandes en retard" value={String(stats.data.late)} />
              <Figure
                label={`Étudiants satisfaits (${stats.data.ratings} évaluation${stats.data.ratings > 1 ? 's' : ''})`}
                value={decimal(stats.data.satisfiedPercent, '%')}
              />
            </div>
            <Card>
              <h2 className="mb-4 text-lg font-bold text-ink">Répartition par statut</h2>
              <ul className="grid gap-2 sm:grid-cols-2 xl:grid-cols-4">
                {STATUSES.map((s) => (
                  <li key={s} className="flex items-center justify-between rounded-lg bg-surface px-4 py-3">
                    <StatusBadge status={s} />
                    <span className="text-xl font-bold text-ink" aria-label={`${statusLabel(s)} : ${stats.data.byStatus[s] ?? 0}`}>
                      {stats.data.byStatus[s] ?? 0}
                    </span>
                  </li>
                ))}
              </ul>
            </Card>
            <p className="rounded-lg bg-white/95 px-4 py-2 text-sm text-muted">Objectif du PRD : au moins 80 % d'étudiants satisfaits (note de 4 ou 5 sur 5).</p>
          </>
        )}
      </div>
    </AppShell>
  )
}

function Figure({ label, value }: { label: string; value: string }) {
  return (
    <Card>
      <p className="text-sm font-semibold tracking-wide text-muted uppercase">{label}</p>
      <p className="mt-2 text-3xl font-bold text-ink">{value}</p>
    </Card>
  )
}
