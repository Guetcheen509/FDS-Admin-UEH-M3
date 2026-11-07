/** Entrées du panneau latéral, par rôle (maquettes A.2 à A.4 ; PRD §5). */
export type NavigationEntry = { label: string; href: string }

export const navigationByRole: Record<string, readonly NavigationEntry[]> = {
  etudiant: [
    { label: 'Mes demandes', href: '/mes-demandes' },
    { label: 'Nouvelle demande', href: '/nouvelle-demande' },
  ],
  agent: [
    { label: 'File de demandes', href: '/agent' },
    { label: 'Tableau de bord', href: '/tableau-de-bord' },
  ],
  responsable: [
    { label: 'Tableau de bord', href: '/tableau-de-bord' },
    { label: 'File de demandes', href: '/agent' },
    { label: 'Statistiques', href: '/statistiques' },
    { label: 'Types de documents', href: '/types-de-documents' },
  ],
}

/** Rafraîchissement des écrans de suivi (SOLUTION_DESIGN.md §8). */
export const REFRESH_INTERVAL_MS = 30_000
