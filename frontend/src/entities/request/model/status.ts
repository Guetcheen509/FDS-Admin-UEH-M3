/**
 * Vocabulaire d'affichage des statuts (GLOSSARY.md). La machine à états, elle,
 * vit dans la BLL du backend : l'API fournit `nextStatus`, ce fichier ne fait
 * que nommer et colorer.
 */

export const STATUS_LABELS: Record<string, string> = {
  soumise: 'Soumise',
  recue: 'Reçue',
  en_traitement: 'En traitement',
  prete: 'Prête',
  remise: 'Remise',
  rejetee: 'Rejetée',
  annulee: 'Annulée',
  expiree: 'Expirée',
}

/** Couleurs des badges de la maquette A.4 ; le texte reste toujours affiché. */
export const STATUS_BADGE_CLASSES: Record<string, string> = {
  soumise: 'bg-indigo-100 text-indigo-800',
  recue: 'bg-sky-100 text-sky-800',
  en_traitement: 'bg-amber-100 text-amber-900',
  prete: 'bg-green-100 text-green-800',
  remise: 'bg-slate-200 text-slate-800',
  rejetee: 'bg-red-100 text-red-800',
  annulee: 'bg-slate-200 text-slate-800',
  expiree: 'bg-slate-200 text-slate-800',
}

/** Libellé du bouton de l'agent pour faire passer une demande à ce statut (maquette A.4). */
export const ACTION_LABELS: Record<string, string> = {
  recue: 'Accuser réception',
  en_traitement: 'Démarrer le traitement',
  prete: 'Marquer comme prête',
  remise: 'Enregistrer la remise',
}

/** Étapes de la frise de suivi (maquette A.3). */
export const TIMELINE_STEPS = ['soumise', 'recue', 'en_traitement', 'prete', 'remise'] as const

export function statusLabel(status: string): string {
  return STATUS_LABELS[status] ?? status
}

export function actionLabel(nextStatus: string): string {
  return ACTION_LABELS[nextStatus] ?? `Passer à « ${statusLabel(nextStatus)} »`
}

/** Qui a fait un changement, vu par l'étudiant (« Vous ») ou par l'agent (« Étudiant »). */
export function authorLabel(role: string, viewer: 'etudiant' | 'agent'): string {
  if (role === 'etudiant') return viewer === 'etudiant' ? 'Vous' : 'Étudiant'
  if (role === 'agent') return 'Agent administratif'
  if (role === 'responsable') return 'Responsable administratif'
  return 'Système'
}
