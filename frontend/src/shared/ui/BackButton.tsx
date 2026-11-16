import { useLocation, useNavigate } from 'react-router-dom'

/**
 * Bouton « Retour » commun à toutes les pages sauf l'accueil (US-030).
 *
 * Revient à la page précédente de l'application. Si la page a été ouverte
 * directement (lien d'un e-mail, favori), il n'y a rien avant elle : on mène
 * alors à `fallback` plutôt que de quitter le site.
 */
export function BackButton({ fallback = '/', className = '' }: { fallback?: string; className?: string }) {
  const navigate = useNavigate()
  // React Router donne la clé « default » à la première page ouverte dans l'onglet.
  const hasPreviousPage = useLocation().key !== 'default'

  return (
    <button
      type="button"
      onClick={() => (hasPreviousPage ? navigate(-1) : navigate(fallback))}
      className={`inline-flex min-h-6 items-center gap-1 rounded-lg px-2 py-1 font-semibold text-primary hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary ${className}`}
    >
      <span aria-hidden="true">←</span> Retour
    </button>
  )
}
