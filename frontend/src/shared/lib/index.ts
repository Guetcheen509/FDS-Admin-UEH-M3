/** Joint une URL de base et un chemin sans doubler ni perdre la barre oblique. */
export function joinUrl(base: string, path: string): string {
  return `${base.replace(/\/+$/, '')}/${path.replace(/^\/+/, '')}`
}

const HAITI_TIME_ZONE = 'America/Port-au-Prince'

/** « 5 nov. 2026 · 21:04 », à l'heure d'Haïti (les dates arrivent en UTC). */
export function formatDateTime(date: Date): string {
  const day = date.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric', timeZone: HAITI_TIME_ZONE })
  const time = date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit', timeZone: HAITI_TIME_ZONE })
  return `${day} · ${time}`
}

/** « 5 nov. », à l'heure d'Haïti. */
export function formatShortDate(date: Date): string {
  return date.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', timeZone: HAITI_TIME_ZONE })
}
