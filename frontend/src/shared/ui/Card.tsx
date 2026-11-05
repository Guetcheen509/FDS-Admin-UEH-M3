import type { ReactNode } from 'react'

/** Carte blanche opaque : tout contenu posé sur le fond photo passe par ici (contraste ≥ 4,5:1). */
export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <section className={`rounded-2xl border border-slate-200 bg-white p-6 shadow-sm ${className}`}>{children}</section>
}
