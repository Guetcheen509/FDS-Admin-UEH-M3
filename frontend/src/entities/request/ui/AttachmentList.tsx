import { useState } from 'react'
import { getAttachmentFile, type Attachment } from '../../../shared/api'
import { formatDateTime } from '../../../shared/lib'

const KIND_LABELS: Record<string, string> = {
  carte: "Carte d'étudiant",
  justificatif: 'Pièce justificative',
  document_final: 'Document final',
}

function formatSize(bytes: number): string {
  return bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} Ko` : `${(bytes / 1024 / 1024).toFixed(1)} Mo`
}

/** Pièces d'une demande (maquette A.4) ; « Ouvrir » les lit avec le jeton de la session. */
export function AttachmentList({ requestId, attachments }: { requestId: number; attachments: Attachment[] }) {
  const [error, setError] = useState<string | null>(null)

  async function open(attachment: Attachment) {
    setError(null)
    try {
      const blob = await getAttachmentFile(requestId, attachment.id)
      window.open(URL.createObjectURL(blob), '_blank', 'noopener')
    } catch (e) {
      setError(e instanceof Error ? e.message : "Impossible d'ouvrir ce fichier.")
    }
  }

  if (attachments.length === 0) return <p className="text-muted">Aucune pièce jointe.</p>
  return (
    <div className="space-y-2">
      <ul className="space-y-2">
        {attachments.map((a) => (
          <li key={a.id} className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-surface px-4 py-3">
            <span className="text-ink">
              <span className="font-semibold">{KIND_LABELS[a.kind] ?? a.kind}</span> — {a.filename}{' '}
              <span className="text-sm text-muted">({formatSize(a.size)})</span>
            </span>
            {a.deletedAt ? (
              <span className="text-sm text-muted">Supprimée le {formatDateTime(a.deletedAt)}</span>
            ) : (
              <button
                type="button"
                onClick={() => void open(a)}
                className="rounded-lg border border-slate-300 px-3 py-1 text-sm font-semibold text-ink hover:bg-white focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
              >
                {a.kind === 'document_final' ? 'Télécharger le document' : 'Ouvrir'}
              </button>
            )}
          </li>
        ))}
      </ul>
      {error && (
        <p role="alert" className="text-danger">
          {error}
        </p>
      )}
    </div>
  )
}
