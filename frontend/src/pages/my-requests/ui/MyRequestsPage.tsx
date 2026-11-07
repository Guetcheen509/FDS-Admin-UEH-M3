import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { AttachmentList, FinalDocumentCard, MessageThread, RatingPanel, StatusBadge, StatusHistory, StatusTimeline } from '../../../entities/request'
import { cancelRequest, getDocumentTypes, getMyRequests, getRequest, getStudyYears, modifyRequest, type RequestDetail } from '../../../shared/api'
import { REFRESH_INTERVAL_MS } from '../../../shared/config'
import { useShellSession } from '../../../entities/session'
import { formatDateTime } from '../../../shared/lib'
import { AppShell, ArchiveTabs, Card } from '../../../shared/ui'

/** Suivi des demandes de l'étudiant, d'après la maquette A.3 (US-005). */
export function MyRequestsPage() {
  const shell = useShellSession('/mes-demandes')
  const [chosenId, setChosenId] = useState<number | null>(null)
  const [archived, setArchived] = useState(false)
  const mine = useQuery({
    queryKey: ['my-requests', archived],
    queryFn: () => getMyRequests(archived),
    refetchInterval: REFRESH_INTERVAL_MS,
  })
  const requests = mine.data ?? []
  // Lien d'un e-mail (US-021) : `?demande=<id>` ouvre cette demande, si elle est bien à l'étudiant.
  const linked = Number(useSearchParams()[0].get('demande'))
  const linkedId = requests.some((r) => r.id === linked) ? linked : null
  const selectedId = (chosenId !== null && requests.some((r) => r.id === chosenId) ? chosenId : null) ?? linkedId ?? requests[0]?.id ?? null

  return (
    <AppShell
      title="Mes demandes"
      {...shell}
    >
      <ArchiveTabs archived={archived} onChange={setArchived} />
      {mine.isError && (
        <Card className="text-danger">
          <p role="alert">Impossible de charger vos demandes. Réessayez dans un instant.</p>
        </Card>
      )}
      {archived && mine.isSuccess && requests.length === 0 && (
        <Card className="text-muted">Aucune demande archivée : une demande close y passe au bout de 6 mois.</Card>
      )}
      {!archived && mine.isSuccess && requests.length === 0 && (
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
      {r.canEdit && <EditActions request={r} />}
      {r.status === 'prete' && (
        <section role="status" className="rounded-2xl border border-green-300 bg-green-50 p-6">
          <p className="text-lg font-bold text-green-900">Votre document est prêt.</p>
          <p className="mt-1 text-green-900">
            Présentez-vous au secrétariat de la Faculté avec votre carte d'étudiant et votre numéro de ticket{' '}
            <strong className="font-mono">{r.ticket}</strong> pour le retirer.
          </p>
        </section>
      )}
      <FinalDocumentCard requestId={r.id} attachments={r.attachments} />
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
      {r.status === 'remise' && (
        <Card>
          <RatingPanel requestId={r.id} />
        </Card>
      )}
      <Card>
        <h3 className="mb-3 text-lg font-bold text-ink">Messages avec le secrétariat</h3>
        <MessageThread requestId={r.id} viewer="etudiant" />
      </Card>
    </>
  )
}

/** Modifier ou annuler, tant que la demande est Soumise (US-013) ; la BLL décide via `canEdit`. */
function EditActions({ request }: { request: RequestDetail }) {
  const queryClient = useQueryClient()
  const [editing, setEditing] = useState(false)
  const refresh = (updated: RequestDetail) => {
    queryClient.setQueryData(['request', request.id], updated)
    void queryClient.invalidateQueries({ queryKey: ['my-requests'] })
    setEditing(false)
  }
  const cancel = useMutation({ mutationFn: () => cancelRequest(request.id), onSuccess: refresh })

  return (
    <Card className="space-y-4">
      <p className="text-muted">Tant qu'aucun agent ne l'a reçue, vous pouvez encore modifier ou annuler cette demande.</p>
      <div className="flex flex-col gap-3 sm:flex-row sm:flex-wrap">
        <button
          type="button"
          onClick={() => setEditing(!editing)}
          className="w-full rounded-lg bg-primary px-5 py-3 font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 sm:w-auto"
        >
          {editing ? 'Fermer' : 'Modifier'}
        </button>
        <button
          type="button"
          disabled={cancel.isPending}
          onClick={() => window.confirm('Annuler définitivement cette demande ?') && cancel.mutate()}
          className="w-full rounded-lg border border-red-300 px-5 py-3 font-semibold text-danger hover:bg-red-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-danger disabled:opacity-60 sm:w-auto"
        >
          Annuler la demande
        </button>
      </div>
      {cancel.isError && <p role="alert" className="text-danger">{cancel.error.message}</p>}
      {editing && <EditForm request={request} onSaved={refresh} />}
    </Card>
  )
}

function EditForm({ request, onSaved }: { request: RequestDetail; onSaved: (r: RequestDetail) => void }) {
  const types = useQuery({ queryKey: ['document-types'], queryFn: () => getDocumentTypes() })
  const years = useQuery({ queryKey: ['study-years'], queryFn: () => getStudyYears() })
  const currentType = types.data?.find((t) => t.label === request.documentType)
  const [typeId, setTypeId] = useState<string>('')
  const [studyYear, setStudyYear] = useState(request.studyYear ?? '')
  const [card, setCard] = useState<File | null>(null)
  const [others, setOthers] = useState<File[]>([])
  const chosenId = typeId || (currentType ? String(currentType.id) : '')
  const chosen = types.data?.find((t) => String(t.id) === chosenId)
  const save = useMutation({
    mutationFn: () =>
      modifyRequest(request.id, {
        documentTypeId: Number(chosenId),
        studyYear: chosen?.requiresStudyYear ? studyYear || null : null,
        card,
        attachments: others,
      }),
    onSuccess: onSaved,
  })
  const field = 'mt-2 w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-ink'
  const label = 'block text-sm font-semibold tracking-wide text-muted uppercase'

  return (
    <form
      className="space-y-4"
      onSubmit={(e) => {
        e.preventDefault()
        save.mutate()
      }}
    >
      <div>
        <label htmlFor="edit-type" className={label}>Type de document</label>
        <select id="edit-type" value={chosenId} onChange={(e) => setTypeId(e.target.value)} className={field}>
          {types.data?.map((t) => (
            <option key={t.id} value={t.id}>{t.label}</option>
          ))}
        </select>
      </div>
      {chosen?.requiresStudyYear && (
        <div>
          <label htmlFor="edit-year" className={label}>Année d'études</label>
          <select id="edit-year" value={studyYear} onChange={(e) => setStudyYear(e.target.value)} className={field}>
            <option value="">Choisissez l'année…</option>
            {years.data?.map((y) => (
              <option key={y} value={y}>{y}</option>
            ))}
          </select>
        </div>
      )}
      <div>
        <label htmlFor="edit-card" className={label}>Nouvelle carte d'étudiant (facultatif)</label>
        <input id="edit-card" type="file" accept=".pdf,.jpg,.jpeg,.png" onChange={(e) => setCard(e.target.files?.[0] ?? null)} className={field} />
      </div>
      <div>
        <label htmlFor="edit-pieces" className={label}>Nouvelles pièces (facultatif, remplacent les anciennes)</label>
        <input id="edit-pieces" type="file" multiple accept=".pdf,.jpg,.jpeg,.png" onChange={(e) => setOthers(Array.from(e.target.files ?? []))} className={field} />
      </div>
      {save.isError && <p role="alert" className="rounded-lg bg-red-50 px-4 py-3 text-danger">{save.error.message}</p>}
      <button type="submit" disabled={!chosenId || save.isPending} className="w-full rounded-lg bg-primary px-5 py-3 font-semibold text-white hover:bg-primary-dark disabled:opacity-60 sm:w-auto">
        {save.isPending ? 'Enregistrement…' : 'Enregistrer les modifications'}
      </button>
    </form>
  )
}
