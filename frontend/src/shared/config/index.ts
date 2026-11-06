/** Lecture de l'environnement : le seul endroit qui touche import.meta.env. */

const DEFAULT_API_URL = 'http://localhost:8000'

export const config = {
  apiUrl: import.meta.env.VITE_API_URL || DEFAULT_API_URL,
  /** Photo du campus, fond de toutes les pages (ADR-011). */
  backgroundImage: '/images/campus-fds.webp',
} as const

export { navigationByRole, REFRESH_INTERVAL_MS } from './navigation'
export type { NavigationEntry } from './navigation'
