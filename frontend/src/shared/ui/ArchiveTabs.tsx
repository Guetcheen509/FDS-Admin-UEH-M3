/** Onglets « En cours » / « Archives » (US-022) ; boutons pleins, bien visibles sur la photo (US-026). */
export function ArchiveTabs({ archived, onChange }: { archived: boolean; onChange: (archived: boolean) => void }) {
  const tab = (value: boolean, label: string) => {
    const selected = archived === value
    return (
      <button
        type="button"
        role="tab"
        aria-selected={selected}
        onClick={() => onChange(value)}
        className={`rounded-lg px-5 py-2.5 font-semibold shadow-sm focus:outline-none focus-visible:ring-2 focus-visible:ring-accent focus-visible:ring-offset-2 ${
          selected ? 'bg-navy-900 text-white' : 'border border-slate-300 bg-white text-ink hover:bg-slate-100'
        }`}
      >
        {label}
      </button>
    )
  }
  return (
    <div role="tablist" aria-label="Demandes en cours ou archivées" className="mb-4 grid grid-cols-2 gap-2 sm:flex">
      {tab(false, 'En cours')}
      {tab(true, 'Archives')}
    </div>
  )
}
