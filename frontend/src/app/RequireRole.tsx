import type { ReactNode } from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { homePathForRole, useSession } from '../entities/session'
import { getToken } from '../shared/api'

/**
 * Garde d'une page privée (US-009). Le vrai contrôle est fait par l'API (401 / 403 / 404) ;
 * ceci n'évite que d'afficher une page vide : sans session → connexion, mauvais rôle → son espace.
 */
export function RequireRole({ roles, children }: { roles: string[]; children: ReactNode }) {
  const { account, isLoading } = useSession()
  const location = useLocation()
  // La page demandée suit la connexion (US-021 : lien d'un e-mail vers une demande).
  const login = `/connexion?suite=${encodeURIComponent(location.pathname + location.search)}`
  if (!getToken()) return <Navigate to={login} replace />
  if (isLoading) {
    return (
      <p role="status" className="p-10 text-center text-muted">
        Chargement de votre session…
      </p>
    )
  }
  if (!account) return <Navigate to={login} replace />
  if (!roles.includes(account.role)) return <Navigate to={homePathForRole(account.role)} replace />
  return <>{children}</>
}
