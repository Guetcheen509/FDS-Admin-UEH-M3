import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState, type FormEvent } from 'react'
import { getMessages, postMessage } from '../../../shared/api'
import { REFRESH_INTERVAL_MS } from '../../../shared/config'
import { formatDateTime } from '../../../shared/lib'
import { authorLabel } from '../model/status'

const MAX_LENGTH = 1000

/** Fil de messages d'une demande (US-023) ; rafraîchi toutes les 30 s, sans temps réel. */
export function MessageThread({ requestId, viewer }: { requestId: number; viewer: 'etudiant' | 'agent' }) {
  const queryClient = useQueryClient()
  const key = ['messages', requestId]
  const thread = useQuery({ queryKey: key, queryFn: () => getMessages(requestId), refetchInterval: REFRESH_INTERVAL_MS })
  const [text, setText] = useState('')
  const send = useMutation({
    mutationFn: (body: string) => postMessage(requestId, body),
    onSuccess: (updated) => {
      setText('')
      queryClient.setQueryData(key, updated)
    },
  })
  const submit = (event: FormEvent) => {
    event.preventDefault()
    send.mutate(text)
  }

  if (thread.isError) return <p role="alert" className="text-danger">Impossible de charger les messages.</p>
  if (!thread.data) return <p className="text-muted">Chargement des messages…</p>
  const { messages, canWrite } = thread.data

  return (
    <div className="space-y-3">
      {messages.length === 0 ? (
        <p className="text-muted">Aucun message pour l'instant.</p>
      ) : (
        <ol className="space-y-2" aria-label="Messages">
          {messages.map((m) => (
            <li key={m.id} className={`rounded-lg px-4 py-3 ${m.mine ? 'ml-8 bg-navy-900/5' : 'mr-8 bg-surface'}`}>
              <p className="text-sm text-muted">
                {m.mine ? 'Vous' : authorLabel(m.authorRole, viewer)} · {formatDateTime(m.createdAt)}
              </p>
              <p className="whitespace-pre-line text-ink">{m.body}</p>
            </li>
          ))}
        </ol>
      )}
      {canWrite ? (
        <form onSubmit={submit} className="space-y-2">
          <label htmlFor={`message-${requestId}`} className="block text-sm font-semibold text-ink">
            Votre message
          </label>
          <textarea
            id={`message-${requestId}`}
            value={text}
            maxLength={MAX_LENGTH}
            rows={3}
            onChange={(e) => setText(e.target.value)}
            className="w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-ink focus:border-primary focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
          />
          <div className="flex items-center justify-between gap-2">
            <span className="text-sm text-muted">
              {text.length} / {MAX_LENGTH}
            </span>
            <button
              type="submit"
              disabled={!text.trim() || send.isPending}
              className="rounded-lg bg-primary px-5 py-2 font-semibold text-white hover:bg-primary-dark disabled:opacity-60"
            >
              Envoyer
            </button>
          </div>
          {send.isError && (
            <p role="alert" className="rounded-lg bg-red-50 px-4 py-3 text-danger">
              {send.error.message}
            </p>
          )}
        </form>
      ) : (
        <p className="text-sm text-muted">Lecture seule.</p>
      )}
    </div>
  )
}
