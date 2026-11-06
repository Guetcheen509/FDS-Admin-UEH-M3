import { useMutation, useQuery } from '@tanstack/react-query'
import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { getDocumentTypes, getStudyYears, submitRequest, type SubmitRequestInput, type SubmittedRequest } from '../../../shared/api'
import { demoStudent, studentNavigation } from '../../../shared/config'
import { useShellSession } from '../../../entities/session'
import { AppShell, Card } from '../../../shared/ui'

const fieldLabel = 'block text-sm font-semibold tracking-wide text-muted uppercase'
const fieldInput =
  'mt-2 w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-ink focus:border-primary focus:outline-none focus-visible:ring-2 focus-visible:ring-primary'

/** Soumission d'une demande, d'après la maquette A.2 (US-004, squelette sans fichiers). */
export function NewRequestPage() {
  const shell = useShellSession(demoStudent)
  const [submitted, setSubmitted] = useState<SubmittedRequest | null>(null)

  return (
    <AppShell
      title="Nouvelle demande"
      navItems={studentNavigation.map((item) => ({ ...item, active: item.href === '/nouvelle-demande' }))}
      {...shell}
    >
      {submitted ? (
        <SubmissionSuccess request={submitted} onAnother={() => setSubmitted(null)} />
      ) : (
        <div className="grid gap-6 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
          <NewRequestForm onSubmitted={setSubmitted} />
          <AsideHelp />
        </div>
      )}
    </AppShell>
  )
}

function NewRequestForm({ onSubmitted }: { onSubmitted: (request: SubmittedRequest) => void }) {
  const types = useQuery({ queryKey: ['document-types'], queryFn: () => getDocumentTypes() })
  const years = useQuery({ queryKey: ['study-years'], queryFn: () => getStudyYears() })
  const [typeId, setTypeId] = useState('')
  const [studyYear, setStudyYear] = useState('')
  const mutation = useMutation({ mutationFn: (input: SubmitRequestInput) => submitRequest(input), onSuccess: onSubmitted })

  const selectedType = types.data?.find((t) => String(t.id) === typeId)
  const needsYear = selectedType?.requiresStudyYear ?? false

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (!selectedType) return
    mutation.mutate({ documentTypeId: selectedType.id, studyYear: needsYear ? studyYear || null : null })
  }

  return (
    <Card>
      <p className="mb-6 text-muted">Choisissez le type de document et, pour un relevé de notes, l'année d'études concernée.</p>
      {types.isError && (
        <p role="alert" className="mb-4 text-danger">
          Impossible de charger les types de documents. Réessayez dans un instant.
        </p>
      )}
      <form onSubmit={handleSubmit} noValidate className="space-y-6">
        <div>
          <label htmlFor="document-type" className={fieldLabel}>
            Type de document
          </label>
          <select
            id="document-type"
            required
            value={typeId}
            onChange={(e) => {
              setTypeId(e.target.value)
              setStudyYear('')
            }}
            className={fieldInput}
          >
            <option value="">Choisissez un document…</option>
            {types.data?.map((t) => (
              <option key={t.id} value={t.id}>
                {t.label}
              </option>
            ))}
          </select>
          {selectedType && (
            <p className="mt-2 text-success">Délai standard indiqué : {selectedType.delayDays} jours</p>
          )}
        </div>

        {needsYear && (
          <div>
            <label htmlFor="study-year" className={fieldLabel}>
              Année d'études
            </label>
            <select id="study-year" required value={studyYear} onChange={(e) => setStudyYear(e.target.value)} className={fieldInput}>
              <option value="">Choisissez l'année…</option>
              {years.data?.map((y) => (
                <option key={y} value={y}>
                  {y}
                </option>
              ))}
            </select>
          </div>
        )}

        {mutation.isError && (
          <p role="alert" className="rounded-lg bg-red-50 px-4 py-3 text-danger">
            {mutation.error.message}
          </p>
        )}

        <div className="flex flex-wrap justify-end gap-3">
          <Link
            to="/"
            className="rounded-lg border border-slate-300 px-6 py-3 font-semibold text-ink hover:bg-slate-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
            Annuler
          </Link>
          <button
            type="submit"
            disabled={!selectedType || mutation.isPending}
            className="rounded-lg bg-primary px-6 py-3 font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {mutation.isPending ? 'Envoi…' : 'Soumettre la demande'}
          </button>
        </div>
      </form>
    </Card>
  )
}

function AsideHelp() {
  return (
    <Card className="h-fit space-y-6">
      <div>
        <h2 className="font-bold text-ink">Pièces requises pour ce document</h2>
        <p className="mt-2 text-ink">✓ Copie de la carte d'étudiant</p>
        <p className="mt-2 rounded-lg bg-surface px-3 py-2 text-sm text-muted">
          Le dépôt de la carte en ligne arrive dans une prochaine version de l'application.
        </p>
      </div>
      <hr className="border-slate-200" />
      <div>
        <h2 className="font-bold text-ink">Après l'envoi</h2>
        <p className="mt-2 text-muted">
          Un numéro de ticket vous est attribué immédiatement. Présentez-le au secrétariat pour retirer votre document.
        </p>
      </div>
    </Card>
  )
}

function SubmissionSuccess({ request, onAnother }: { request: SubmittedRequest; onAnother: () => void }) {
  return (
    <Card className="mx-auto max-w-2xl text-center">
      <p role="status" className="text-xl font-bold text-success">
        ✓ Demande enregistrée avec succès
      </p>
      <p className="mt-4 text-muted">Votre numéro de ticket :</p>
      <p className="mt-1 font-mono text-3xl font-bold tracking-wide text-ink">{request.ticket}</p>
      <p className="mt-4 text-muted">Statut : Soumise. Conservez ce numéro : il vous sera demandé au secrétariat.</p>
      <button
        type="button"
        onClick={onAnother}
        className="mt-6 rounded-lg bg-primary px-6 py-3 font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
      >
        Faire une autre demande
      </button>
    </Card>
  )
}
