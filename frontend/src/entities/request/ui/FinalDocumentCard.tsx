import { useState } from 'react'
import { getAttachmentFile, type Attachment } from '../../../shared/api'
import { formatDateTime } from '../../../shared/lib'

/** Le document final déposé par l'agent (US-019), mis en avant pour l'étudiant : un encadré et un bouton. */
export function FinalDocumentCard({ requestId, attachments }: { requestId: number; attachments: Attachment[] }) {
  const [error, setError] = useState<string | null>(null)
  const document = attachments.find((a) => a.kind === 'document_final' && !a.deletedAt)
  if (!document) return null

  async function download(chosen: Attachment) {
    setError(null)
    try {
      const blob = await getAttachmentFile(requestId, chosen.id)
      const link = window.document.createElement('a')
      link.href = URL.createObjectURL(blob)
      link.download = chosen.filename
      link.click()
      URL.revokeObjectURL(link.href)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Impossible de télécharger le document.')
    }
  }

  return (
    <section aria-label="Document final" className="rounded-2xl border border-green-300 bg-green-50 p-6">
      <p className="text-lg font-bold text-green-900">Votre document final est disponible.</p>
      <p className="mt-1 text-green-900">
        {document.filename} — déposé le {formatDateTime(document.uploadedAt)}.
      </p>
      <button
        type="button"
        onClick={() => void download(document)}
        className="mt-4 rounded-lg bg-primary px-5 py-3 font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
      >
        Télécharger le document final
      </button>
      {error && (
        <p role="alert" className="mt-3 text-danger">
          {error}
        </p>
      )}
    </section>
  )
}
