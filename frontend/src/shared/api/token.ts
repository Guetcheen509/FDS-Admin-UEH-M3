/**
 * Le jeton de connexion, gardé dans le localStorage (SOLUTION_DESIGN.md ADR-012).
 * Seul `shared/api` le lit ; il ne doit jamais être affiché ni journalisé.
 */

const TOKEN_KEY = 'fds-admin.token'

function storage(): Storage | null {
  try {
    return globalThis.localStorage ?? null
  } catch {
    return null
  }
}

export function getToken(): string | null {
  return storage()?.getItem(TOKEN_KEY) ?? null
}

export function setToken(token: string): void {
  storage()?.setItem(TOKEN_KEY, token)
}

export function clearToken(): void {
  storage()?.removeItem(TOKEN_KEY)
}
