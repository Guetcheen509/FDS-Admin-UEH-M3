import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { AttachmentList, StatusBadge, StatusHistory, StatusTimeline } from '../../../entities/request'
import { getMyRequests, getRequest } from '../../../shared/api'
import { REFRESH_INTERVAL_MS } from '../../../shared/config'
import { useShellSession } from '../../../entities/session'
import { formatDateTime } from '../../../shared/lib'
import { AppShell, Card } from '../../../shared/ui'

/** Suivi des demandes de l'étudiant, d'après la maquette A.3 (US-005). */
export function MyRequestsPage() {
  const shell = useShellSession('/mes-demandes')
  const [chosenId, setChosenId] = useState<number | null>(null)
  const mine = useQuery({ queryKey: ['my-requests'], queryFn: () => getMyRequests(), refetchInterval: REFRESH_INTERVAL_MS })
  const requests = mine.data ?? []
  const selectedId = chosenId ?? requests[0]?.id ?? null

  return (
    <AppShell
      title="Mes demandes"
      {...shell}
    >
      {mine.isError && (
        <Card className="text-danger">
          <p role="alert">Impossible de charger vos demandes. Réessayez dans un instant.</p>
        </Card>
      )}
      {mine.isSuccess && requests.length === 0 && (
        <Card className="text-center">
          <p className="text-muted">Vous n'avez encore aucune demande.</p>
          <Link
            to="/nouvelle-demande"
            className="mt-4 inline-block rounded-lg bg-primary px-5 py-3 font-semibold text-white hover:bg-primary-dark"
          >
            Faire une demande
          </Link>
        </Card>
      )}
      {requests.length > 0 && (
        <div className="space-y-6">
          <Card>
            <label htmlFor="my-request" className="block text-sm font-semibold tracking-wide text-muted uppercase">
              Demande suivie
            </label>
            <select
              id="my-request"
              value={selectedId ?? ''}
              onChange={(e) => setChosenId(Number(e.target.value))}
              className="mt-2 w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-ink focus:border-primary focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
              {requests.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.ticket} — {r.documentType}
                </option>
              ))}
            </select>
          </Card>
          {selectedId !== null && <RequestTracking requestId={selectedId} />}
        </div>
      )}
    </AppShell>
  )
}

function RequestTracking({ requestId }: { requestId: number }) {
  const detail = useQuery({
    queryKey: ['request', requestId],
    queryFn: () => getRequest(requestId),
    refetchInterval: REFRESH_INTERVAL_MS,
  })
  if (detail.isError) {
    return (
      <Card className="text-danger">
        <p role="alert">Impossible de charger cette demande.</p>
      </Card>
    )
  }
  if (!detail.data) return <Card className="text-muted">Chargement…</Card>
  const r = detail.data

  return (
    <>
      <Card className="flex flex-wrap items-center gap-3">
        <h2 className="text-2xl font-bold text-ink">{r.documentType}</h2>
        <StatusBadge status={r.status} />
        <span className="text-muted">Ticket {r.ticket}</span>
      </Card>
      <Card>
        <StatusTimeline status={r.status} history={r.history} />
      </Card>
      {r.status === 'rejetee' && (
        <section role="status" className="rounded-2xl border border-red-300 bg-red-50 p-6">
          <p className="text-lg font-bold text-red-900">Votre demande a été rejetée.</p>
          <p className="mt-1 text-red-900">
            <strong>Motif :</strong> {r.rejectionReason ?? 'non précisé'}
          </p>
          <Link
            to="/nouvelle-demande"
            className="mt-4 inline-block rounded-lg bg-primary px-5 py-3 font-semibold text-white hover:bg-primary-dark"
          >
            Faire une nouvelle demande
          </Link>
        </section>
      )}
      {r.status === 'prete' && (
        <section role="status" className="rounded-2xl border border-green-300 bg-green-50 p-6">
          <p className="text-lg font-bold text-green-900">Votre document est prêt.</p>
          <p className="mt-1 text-green-900">
            Présentez-vous au secrétariat de la Faculté avec votre carte d'étudiant et votre numéro de ticket{' '}
            <strong className="font-mono">{r.ticket}</strong> pour le retirer.
          </p>
        </section>
      )}
      <div className="grid gap-6 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
        <Card>
          <h3 className="mb-3 font-bold text-ink">Historique des statuts</h3>
          <StatusHistory history={r.history} viewer="etudiant" />
        </Card>
        <Card className="h-fit space-y-2 text-ink">
          <h3 className="font-bold">Détails</h3>
          <p>
            <span className="text-muted">Type : </span>
            {r.documentType}
          </p>
          {r.studyYear && (
            <p>
              <span className="text-muted">Année d'études : </span>
              {r.studyYear}
            </p>
          )}
          <p>
            <span className="text-muted">Soumise le : </span>
            {formatDateTime(r.submittedAt)}
          </p>
          <p>
            <span className="text-muted">Retrait : </span>secrétariat de la Faculté
          </p>
          <h3 className="pt-2 font-bold">Pièces jointes</h3>
          <AttachmentList requestId={r.id} attachments={r.attachments} />
        </Card>
      </div>
    </>
  )
}
