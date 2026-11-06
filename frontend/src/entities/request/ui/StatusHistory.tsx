import type { StatusChange } from '../../../shared/api'
import { formatDateTime } from '../../../shared/lib'
import { authorLabel } from '../model/status'
import { StatusBadge } from './StatusBadge'

/** Historique des statuts, le plus récent en haut (maquette A.3). */
export function StatusHistory({ history, viewer }: { history: StatusChange[]; viewer: 'etudiant' | 'agent' }) {
  return (
    <table className="w-full text-left">
      <thead>
        <tr className="border-b border-slate-200 text-sm tracking-wide text-muted uppercase">
          <th className="py-2 pr-4 font-semibold">Date</th>
          <th className="py-2 pr-4 font-semibold">Statut</th>
          <th className="py-2 font-semibold">Par</th>
        </tr>
      </thead>
      <tbody>
        {[...history].reverse().map((change) => (
          <tr key={`${change.newStatus}-${change.changedAt.toISOString()}`} className="border-b border-slate-100">
            <td className="py-3 pr-4 text-ink">{formatDateTime(change.changedAt)}</td>
            <td className="py-3 pr-4">
              <StatusBadge status={change.newStatus} />
              {change.oldStatus === change.newStatus && <span className="ml-2 text-sm text-muted">(modifiée)</span>}
            </td>
            <td className="py-3 text-ink">{authorLabel(change.authorRole, viewer)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
