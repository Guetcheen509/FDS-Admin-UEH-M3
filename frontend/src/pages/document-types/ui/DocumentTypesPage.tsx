import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState, type FormEvent } from 'react'
import { useShellSession } from '../../../entities/session'
import {
  ApiError,
  createDocumentType,
  getAdminDocumentTypes,
  updateDocumentType,
  type AdminDocumentType,
  type DocumentTypeChanges,
} from '../../../shared/api'
import { AppShell, Card } from '../../../shared/ui'

const QUERY_KEY = ['admin-document-types']
const INPUT = 'w-full rounded-lg border border-slate-300 px-3 py-2 text-ink focus:outline-none focus-visible:ring-2 focus-visible:ring-accent'
const BUTTON = 'w-full rounded-lg sm:w-auto bg-primary px-4 py-2 font-semibold text-white hover:bg-primary-dark disabled:opacity-50'

function errorText(error: unknown): string {
  return error instanceof ApiError ? error.message : 'Une erreur est survenue. Réessayez.'
}

/** Gestion des types de documents par le responsable administratif (US-016, PRD capacité 17). */
export function DocumentTypesPage() {
  const shell = useShellSession('/types-de-documents')
  const types = useQuery({ queryKey: QUERY_KEY, queryFn: () => getAdminDocumentTypes() })

  return (
    <AppShell title="Types de documents" {...shell}>
      <div className="space-y-6">
        <NewTypeForm />
        <Card className="overflow-x-auto">
          {types.isError && (
            <p role="alert" className="text-danger">
              Impossible de charger les types de documents.
            </p>
          )}
          {types.data && <TypesTable types={types.data} />}
        </Card>
        <p className="rounded-lg bg-white/95 px-4 py-2 text-sm text-muted">
          Changer un délai ne s'applique qu'aux nouvelles demandes. Un type désactivé n'est plus proposé aux étudiants ; les demandes
          déjà faites ne changent pas.
        </p>
      </div>
    </AppShell>
  )
}

function NewTypeForm() {
  const client = useQueryClient()
  const [label, setLabel] = useState('')
  const [delayDays, setDelayDays] = useState(8)
  const [requiresStudyYear, setRequiresStudyYear] = useState(false)
  const create = useMutation({
    mutationFn: () => createDocumentType({ label, delayDays, requiresStudyYear }),
    onSuccess: () => {
      setLabel('')
      setDelayDays(8)
      setRequiresStudyYear(false)
      void client.invalidateQueries({ queryKey: QUERY_KEY })
    },
  })
  const submit = (event: FormEvent) => {
    event.preventDefault()
    create.mutate()
  }

  return (
    <Card>
      <h2 className="mb-4 text-lg font-bold text-ink">Ajouter un type</h2>
      <form onSubmit={submit} className="flex flex-col gap-4 sm:flex-row sm:flex-wrap sm:items-end">
        <label className="flex flex-col gap-1 font-semibold text-ink">
          Libellé
          <input className={INPUT} value={label} onChange={(e) => setLabel(e.target.value)} required />
        </label>
        <label className="flex flex-col gap-1 font-semibold text-ink">
          Délai (jours)
          <input className={`${INPUT} sm:w-28`} type="number" min={1} max={365} value={delayDays} onChange={(e) => setDelayDays(Number(e.target.value))} />
        </label>
        <label className="flex items-center gap-2 py-2 font-semibold text-ink">
          <input type="checkbox" checked={requiresStudyYear} onChange={(e) => setRequiresStudyYear(e.target.checked)} />
          Année d'études demandée
        </label>
        <button type="submit" className={BUTTON} disabled={create.isPending || label.trim() === ''}>
          Ajouter
        </button>
      </form>
      {create.isError && (
        <p role="alert" className="mt-3 text-danger">
          {errorText(create.error)}
        </p>
      )}
    </Card>
  )
}

function TypesTable({ types }: { types: AdminDocumentType[] }) {
  return (
    <table className="w-full text-left">
      <thead>
        <tr className="border-b border-slate-200 text-sm tracking-wide text-muted uppercase">
          <th className="py-2 pr-4 font-semibold">Libellé</th>
          <th className="py-2 pr-4 font-semibold">Délai</th>
          <th className="py-2 pr-4 font-semibold">Année d'études</th>
          <th className="py-2 pr-4 font-semibold">État</th>
          <th className="py-2 font-semibold">Actions</th>
        </tr>
      </thead>
      <tbody>
        {types.map((t) => (
          <TypeRow key={t.id} type={t} />
        ))}
      </tbody>
    </table>
  )
}

function TypeRow({ type }: { type: AdminDocumentType }) {
  const client = useQueryClient()
  const [label, setLabel] = useState(type.label)
  const [delayDays, setDelayDays] = useState(type.delayDays)
  const save = useMutation({
    mutationFn: (changes: DocumentTypeChanges) => updateDocumentType(type.id, changes),
    onSuccess: () => void client.invalidateQueries({ queryKey: QUERY_KEY }),
  })
  const changed = label !== type.label || delayDays !== type.delayDays

  return (
    <tr className="border-b border-slate-100 align-top">
      <td className="py-3 pr-4">
        <input aria-label={`Libellé de ${type.label}`} className={INPUT} value={label} onChange={(e) => setLabel(e.target.value)} />
        {save.isError && (
          <p role="alert" className="mt-1 text-sm text-danger">
            {errorText(save.error)}
          </p>
        )}
      </td>
      <td className="py-3 pr-4">
        <input
          aria-label={`Délai de ${type.label}`}
          className={`${INPUT} w-24`}
          type="number"
          min={1}
          max={365}
          value={delayDays}
          onChange={(e) => setDelayDays(Number(e.target.value))}
        />
      </td>
      <td className="py-3 pr-4">
        <input
          type="checkbox"
          aria-label={`Année d'études demandée pour ${type.label}`}
          checked={type.requiresStudyYear}
          onChange={(e) => save.mutate({ requiresStudyYear: e.target.checked })}
        />
      </td>
      <td className="py-3 pr-4 text-ink">{type.active ? 'Proposé' : 'Désactivé'}</td>
      <td className="flex flex-wrap gap-2 py-3">
        <button type="button" className={BUTTON} disabled={!changed || save.isPending} onClick={() => save.mutate({ label, delayDays })}>
          Enregistrer
        </button>
        <button
          type="button"
          className="rounded-lg border border-slate-300 px-4 py-2 font-semibold text-ink hover:bg-slate-50"
          onClick={() => save.mutate({ active: !type.active })}
        >
          {type.active ? 'Désactiver' : 'Réactiver'}
        </button>
      </td>
    </tr>
  )
}
