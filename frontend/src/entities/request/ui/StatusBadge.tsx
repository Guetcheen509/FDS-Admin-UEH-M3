import { STATUS_BADGE_CLASSES, statusLabel } from '../model/status'

export function StatusBadge({ status }: { status: string }) {
  return (
    <span className={`inline-block rounded-full px-3 py-1 text-sm font-semibold ${STATUS_BADGE_CLASSES[status] ?? 'bg-slate-200 text-slate-800'}`}>
      {statusLabel(status)}
    </span>
  )
}
