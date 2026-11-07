/** Onglets « En cours » / « Archives » (US-022). */
export function ArchiveTabs({ archived, onChange }: { archived: boolean; onChange: (archived: boolean) => void }) {
  const tab = (value: boolean, label: string) => (
    <button
      type="button"
      role="tab"
      aria-selected={archived === value}
      onClick={() => onChange(value)}
      className={`rounded-t-lg border-b-2 px-4 py-2 font-semibold focus:outline-none focus-visible:ring-2 focus-visible:ring-accent ${
        archived === value ? 'border-navy-900 text-ink' : 'border-transparent text-muted hover:text-ink'
      }`}
    >
      {label}
    </button>
  )
  return (
    <div role="tablist" aria-label="Demandes en cours ou archivées" className="mb-4 flex gap-2 rounded-xl border border-slate-200 bg-white/95 px-2 shadow-sm">
      {tab(false, 'En cours')}
      {tab(true, 'Archives')}
    </div>
  )
}
