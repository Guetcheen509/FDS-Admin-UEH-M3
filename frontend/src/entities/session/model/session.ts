import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { getMe, getToken, logout as clearSession, type Account } from '../../../shared/api'

/** Libellés des rôles (GLOSSARY.md § Acteurs). */
const ROLE_LABELS: Record<string, string> = {
  etudiant: 'Étudiant',
  agent: 'Agent administratif',
  responsable: 'Responsable administratif',
}

export function roleLabel(role: string): string {
  return ROLE_LABELS[role] ?? role
}

/** Où arrive chacun après sa connexion. */
export function homePathForRole(role: string): string {
  return role === 'etudiant' ? '/mes-demandes' : '/agent'
}

/** Ce que l'en-tête affiche pour un compte. */
export function headerUser(account: Account): { name: string; role: string } {
  return { name: `${account.firstName} ${account.lastName}`, role: roleLabel(account.role) }
}

export const SESSION_QUERY_KEY = ['session'] as const

/** Le compte connecté (null sans session), et la déconnexion. */
export function useSession(): { account: Account | null; isLoading: boolean; logout: () => void } {
  const queryClient = useQueryClient()
  const hasToken = getToken() !== null
  const me = useQuery({ queryKey: SESSION_QUERY_KEY, queryFn: () => getMe(), enabled: hasToken, retry: false })

  function logout() {
    clearSession()
    queryClient.clear()
  }

  return { account: hasToken && me.data ? me.data : null, isLoading: hasToken && me.isPending, logout }
}

type ShellUser = { name: string; role: string }

/**
 * Ce que l'en-tête de la coque affiche : le compte connecté avec « Se déconnecter »,
 * sinon l'utilisateur émulé du squelette avec « Se connecter » (jusqu'à US-009).
 */
export function useShellSession(fallback: ShellUser): { user: ShellUser; onLogout?: () => void; showLogin: boolean } {
  const navigate = useNavigate()
  const { account, logout } = useSession()
  if (!account) return { user: fallback, showLogin: true }
  return {
    user: headerUser(account),
    onLogout: () => {
      logout()
      navigate('/connexion')
    },
    showLogin: false,
  }
}

