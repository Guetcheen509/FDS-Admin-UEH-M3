import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { AttachmentList, MessageThread, RatingPanel, StatusBadge, StatusHistory, actionLabel, statusLabel } from '../../../entities/request'
import {
  changeRequestStatus,
  getDocumentTypes,
  getRequest,
  getRequests,
  rejectRequest,
  type RequestFilters,
  type RequestSummary,
  uploadFinalDocument,
} from '../../../shared/api'
import { REFRESH_INTERVAL_MS } from '../../../shared/config'
import { useSession, useShellSession } from '../../../entities/session'
import { formatDateTime } from '../../../shared/lib'
import { AppShell, ArchiveTabs, Card } from '../../../shared/ui'

const FILTERS = [null, 'soumise', 'recue', 'en_traitement', 'prete', 'remise'] as const

/** File des demandes de l'agent, d'après la maquette A.4 (US-005). */
export function AgentQueuePage() {
  const shell = useShellSession('/agent')
  const isAgent = useSession().account?.role === 'agent'
  const [filter, setFilter] = useState<string | null>(null)
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [search, setSearch] = useState<RequestFilters>({})
  const requests = useQuery({
    queryKey: ['requests', search],
    queryFn: () => getRequests(search),
    refetchInterval: REFRESH_INTERVAL_MS,
  })
  const searching = Boolean(search.typeId || search.text?.trim() || search.from || search.to)
  const all = requests.data ?? []
  const shown = filter ? all.filter((r) => r.status === filter) : all

  return (
    <AppShell
      title={isAgent ? 'Demandes à traiter' : 'Demandes du service'}
      {...shell}
    >
      <ArchiveTabs archived={Boolean(search.archived)} onChange={(archived) => setSearch({ ...search, archived })} />
      <SearchBar value={search} onChange={setSearch} />
      <div className="mb-6 grid grid-cols-2 gap-2 sm:flex sm:flex-wrap" role="group" aria-label="Filtrer par statut">
        {FILTERS.map((f) => {
          const count = f ? all.filter((r) => r.status === f).length : all.length
          const active = filter === f
          return (
            <button
              key={f ?? 'toutes'}
              type="button"
              aria-pressed={active}
              onClick={() => setFilter(f)}
              className={`rounded-full border px-4 py-2 font-semibold focus:outline-none focus-visible:ring-2 focus-visible:ring-accent ${
                active ? 'border-navy-900 bg-navy-900 text-white' : 'border-slate-300 bg-white text-ink hover:bg-slate-50'
              }`}
            >
              {f ? statusLabel(f) : 'Toutes'} ({count})
            </button>
          )
        })}
      </div>

      <div className="grid gap-6 xl:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <Card className="overflow-x-auto">
          {requests.isError && (
            <p role="alert" className="text-danger">
              Impossible de charger les demandes. Réessayez dans un instant.
            </p>
          )}
          {requests.isSuccess && shown.length === 0 && (
            <p className="text-muted">{searching ? 'Aucune demande ne correspond à ces critères.' : 'Aucune demande pour ce filtre.'}</p>
          )}
          {shown.length > 0 && <RequestTable requests={shown} selectedId={selectedId} onSelect={setSelectedId} />}
        </Card>
        {selectedId !== null ? (
          <RequestPanel requestId={selectedId} readOnly={!isAgent} />
        ) : (
          <Card className="h-fit text-muted">Choisissez une demande dans la liste pour la traiter.</Card>
        )}
      </div>
    </AppShell>
  )
}

const FIELD = 'w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-ink focus:outline-none focus-visible:ring-2 focus-visible:ring-accent'

/** Recherche et filtres envoyés au serveur (US-018) ; le statut reste en boutons. */
function SearchBar({ value, onChange }: { value: RequestFilters; onChange: (next: RequestFilters) => void }) {
  const types = useQuery({ queryKey: ['document-types'], queryFn: () => getDocumentTypes() })
  const set = (patch: RequestFilters) => onChange({ ...value, ...patch })
  return (
    <form role="search" aria-label="Rechercher des demandes" className="mb-4 flex flex-col gap-3 rounded-2xl bg-white/95 p-4 shadow-sm sm:flex-row sm:flex-wrap sm:items-end" onSubmit={(e) => e.preventDefault()}>
      <label className="flex w-full flex-col gap-1 text-sm font-semibold text-ink sm:w-auto">
        Rechercher (ticket ou étudiant)
        <input type="search" className={`${FIELD} sm:w-64`} value={value.text ?? ''} onChange={(e) => set({ text: e.target.value })} />
      </label>
      <label className="flex w-full flex-col gap-1 text-sm font-semibold text-ink sm:w-auto">
        Type de document
        <select className={FIELD} value={value.typeId ?? ''} onChange={(e) => set({ typeId: e.target.value ? Number(e.target.value) : null })}>
          <option value="">Tous les types</option>
          {(types.data ?? []).map((t) => (
            <option key={t.id} value={t.id}>
              {t.label}
            </option>
          ))}
        </select>
      </label>
      <label className="flex w-full flex-col gap-1 text-sm font-semibold text-ink sm:w-auto">
        Soumise à partir du
        <input type="date" className={FIELD} value={value.from ?? ''} onChange={(e) => set({ from: e.target.value })} />
      </label>
      <label className="flex w-full flex-col gap-1 text-sm font-semibold text-ink sm:w-auto">
        jusqu'au
        <input type="date" className={FIELD} value={value.to ?? ''} onChange={(e) => set({ to: e.target.value })} />
      </label>
      <button type="button" className="w-full rounded-lg border border-slate-300 bg-white px-4 py-2 font-semibold text-ink hover:bg-slate-50 sm:w-auto" onClick={() => onChange({ archived: value.archived })}>
        Effacer les filtres
      </button>
    </form>
  )
}

function RequestTable({
  requests,
  selectedId,
  onSelect,
}: {
  requests: RequestSummary[]
  selectedId: number | null
  onSelect: (id: number) => void
}) {
  return (
    <table className="w-full text-left">
      <thead>
        <tr className="border-b border-slate-200 text-sm tracking-wide text-muted uppercase">
          <th className="py-2 pr-4 font-semibold">Ticket</th>
          <th className="py-2 pr-4 font-semibold">Étudiant</th>
          <th className="py-2 pr-4 font-semibold">Type</th>
          <th className="py-2 font-semibold">Statut</th>
        </tr>
      </thead>
      <tbody>
        {requests.map((r) => (
          <tr key={r.id} className={`border-b border-slate-100 ${r.id === selectedId ? 'bg-sky-50' : ''}`}>
            <td className="py-3 pr-4">
              <button
                type="button"
                onClick={() => onSelect(r.id)}
                className="font-mono font-bold text-ink underline-offset-2 hover:underline focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
              >
                {r.ticket}
              </button>
            </td>
            <td className="py-3 pr-4 text-ink">{r.studentName}</td>
            <td className="py-3 pr-4 text-ink">
              {r.documentType}
              {r.studyYear ? ` (${r.studyYear})` : ''}
            </td>
            <td className="py-3">
              <StatusBadge status={r.status} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

function RequestPanel({ requestId, readOnly }: { requestId: number; readOnly: boolean }) {
  const queryClient = useQueryClient()
  const detail = useQuery({ queryKey: ['request', requestId], queryFn: () => getRequest(requestId) })
  const advance = useMutation({
    mutationFn: (status: string) => changeRequestStatus(requestId, status),
    onSuccess: (updated) => {
      queryClient.setQueryData(['request', requestId], updated)
      void queryClient.invalidateQueries({ queryKey: ['requests'] })
    },
  })
  const [reason, setReason] = useState('')
  const reject = useMutation({
    mutationFn: (text: string) => rejectRequest(requestId, text),
    onSuccess: (updated) => {
      setReason('')
      queryClient.setQueryData(['request', requestId], updated)
      void queryClient.invalidateQueries({ queryKey: ['requests'] })
    },
  })

  if (detail.isError) {
    return (
      <Card className="h-fit text-danger">
        <p role="alert">Impossible de charger cette demande.</p>
      </Card>
    )
  }
  if (!detail.data) return <Card className="h-fit text-muted">Chargement…</Card>
  const r = detail.data

  return (
    <Card className="h-fit space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="font-mono text-xl font-bold text-ink">{r.ticket}</h2>
        <StatusBadge status={r.status} />
      </div>
      <dl className="space-y-1 text-ink">
        <div>
          <dt className="inline text-muted">Étudiant : </dt>
          <dd className="inline">{r.studentName}</dd>
        </div>
        <div>
          <dt className="inline text-muted">Type : </dt>
          <dd className="inline">
            {r.documentType}
            {r.studyYear ? ` · ${r.studyYear}` : ''} · soumise le {formatDateTime(r.submittedAt)}
          </dd>
        </div>
      </dl>
      <div>
        <h3 className="text-sm font-semibold tracking-wide text-muted uppercase">Action</h3>
        {r.nextStatus ? (
          <button
            type="button"
            disabled={advance.isPending}
            onClick={() => advance.mutate(r.nextStatus as string)}
            className="mt-2 w-full rounded-lg bg-primary px-5 py-3 font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 disabled:opacity-60"
          >
            {actionLabel(r.nextStatus)}
          </button>
        ) : (
          <p className="mt-2 text-muted">
            {readOnly
              ? 'Lecture seule : seul un agent administratif fait avancer une demande.'
              : 'Demande terminée : aucune action possible.'}
          </p>
        )}
        {advance.isError && (
          <p role="alert" className="mt-2 rounded-lg bg-red-50 px-4 py-3 text-danger">
            {advance.error.message}
          </p>
        )}
      </div>
      {r.canReject && (
        <div>
          <label htmlFor="reject-reason" className="text-sm font-semibold tracking-wide text-muted uppercase">
            Rejeter la demande
          </label>
          <textarea
            id="reject-reason"
            value={reason}
            maxLength={500}
            rows={2}
            placeholder="Motif obligatoire (ex. pièce illisible)"
            onChange={(e) => setReason(e.target.value)}
            className="mt-2 w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-ink focus:border-danger focus:outline-none focus-visible:ring-2 focus-visible:ring-danger"
          />
          <button
            type="button"
            disabled={!reason.trim() || reject.isPending}
            onClick={() => reject.mutate(reason)}
            className="mt-2 w-full rounded-lg border border-red-300 bg-white px-5 py-3 font-semibold text-danger hover:bg-red-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-danger disabled:opacity-60"
          >
            Rejeter avec ce motif
          </button>
          <p className="mt-1 text-sm text-muted">Le motif est communiqué à l'étudiant.</p>
          {reject.isError && (
            <p role="alert" className="mt-2 rounded-lg bg-red-50 px-4 py-3 text-danger">
              {reject.error.message}
            </p>
          )}
        </div>
      )}
      {r.canUploadFinal && <FinalDocumentUpload requestId={r.id} />}
      {r.rejectionReason && (
        <p className="rounded-lg bg-red-50 px-4 py-3 text-danger">
          <strong>Motif du rejet :</strong> {r.rejectionReason}
        </p>
      )}
      <div>
        <h3 className="mb-2 text-sm font-semibold tracking-wide text-muted uppercase">Pièces justificatives</h3>
        <AttachmentList requestId={r.id} attachments={r.attachments} />
      </div>
      {r.status === 'remise' && <RatingPanel requestId={r.id} />}
      <div>
        <h3 className="mb-2 text-sm font-semibold tracking-wide text-muted uppercase">Messages</h3>
        <MessageThread requestId={r.id} viewer="agent" />
      </div>
      <div>
        <h3 className="mb-2 text-sm font-semibold tracking-wide text-muted uppercase">Historique</h3>
        <StatusHistory history={r.history} viewer="agent" />
      </div>
    </Card>
  )
}

/** Dépôt facultatif du document final, en PDF, sur une demande Prête (US-019). */
function FinalDocumentUpload({ requestId }: { requestId: number }) {
  const queryClient = useQueryClient()
  const [file, setFile] = useState<File | null>(null)
  const upload = useMutation({
    mutationFn: (chosen: File) => uploadFinalDocument(requestId, chosen),
    onSuccess: (updated) => {
      setFile(null)
      queryClient.setQueryData(['request', requestId], updated)
    },
  })
  return (
    <div>
      <label htmlFor="final-document" className="text-sm font-semibold tracking-wide text-muted uppercase">
        Déposer le document final (PDF)
      </label>
      <input
        id="final-document"
        type="file"
        accept="application/pdf,.pdf"
        onChange={(e) => setFile(e.target.files?.[0] ?? null)}
        className="mt-2 block w-full text-ink"
      />
      <button
        type="button"
        disabled={!file || upload.isPending}
        onClick={() => file && upload.mutate(file)}
        className="mt-2 w-full rounded-lg border border-slate-300 bg-white px-5 py-3 font-semibold text-ink hover:bg-slate-50 disabled:opacity-60"
      >
        Déposer le document
      </button>
      <p className="mt-1 text-sm text-muted">Facultatif. L'étudiant pourra le télécharger ; la remise reste à enregistrer.</p>
      {upload.isSuccess && <p className="mt-2 text-sm text-ink">Document final déposé ✓</p>}
      {upload.isError && (
        <p role="alert" className="mt-2 rounded-lg bg-red-50 px-4 py-3 text-danger">
          {upload.error.message}
        </p>
      )}
    </div>
  )
}
