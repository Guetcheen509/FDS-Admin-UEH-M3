/** Entrées du panneau latéral (maquettes A.2 à A.4). Les rôles sont émulés jusqu'à l'epic-002. */
export const studentNavigation = [
  { label: 'Accueil', href: '/' },
  { label: 'Mes demandes', href: '/mes-demandes' },
  { label: 'Nouvelle demande', href: '/nouvelle-demande' },
  { label: 'Espace agent (démo)', href: '/agent' },
] as const

export const agentNavigation = [
  { label: 'File de demandes', href: '/agent' },
  { label: 'Espace étudiant (démo)', href: '/mes-demandes' },
] as const

export const demoStudent = { name: 'Étudiant Démo', role: 'Étudiant (démonstration)' } as const
export const demoAgent = { name: 'Agent Démo', role: 'Agent administratif (démonstration)' } as const

/** Rafraîchissement des écrans de suivi (SOLUTION_DESIGN.md §8). */
export const REFRESH_INTERVAL_MS = 30_000
