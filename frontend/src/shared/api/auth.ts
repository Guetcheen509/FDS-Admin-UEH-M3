import { apiGet, apiPost } from './http'
import { clearToken, setToken } from './token'

// --- Formes du serveur : ne quittent jamais ce segment. ---

type RegisterDto = { first_name: string; last_name: string; email: string; student_number: string; password: string }
type AccountDto = { id: number; first_name: string; last_name: string; email: string; student_number: string | null; role: string }

// --- Types du frontend. ---

export type RegisterInput = { firstName: string; lastName: string; email: string; studentNumber: string; password: string }
export type Account = { id: number; firstName: string; lastName: string; email: string; studentNumber: string | null; role: string }

export function toAccount(dto: AccountDto): Account {
  return {
    id: dto.id,
    firstName: dto.first_name,
    lastName: dto.last_name,
    email: dto.email,
    studentNumber: dto.student_number,
    role: dto.role,
  }
}

export async function registerStudent(input: RegisterInput, fetchImpl: typeof fetch = fetch): Promise<Account> {
  const body: RegisterDto = {
    first_name: input.firstName,
    last_name: input.lastName,
    email: input.email,
    student_number: input.studentNumber,
    password: input.password,
  }
  return toAccount(await apiPost<AccountDto>('/auth/register', body, fetchImpl))
}

// --- Connexion (US-007) ---

type LoginDto = { access_token: string; token_type: string; expires_at: string; account: AccountDto }

export type LoginResult = { account: Account; expiresAt: Date }

/** Ouvre la session : le jeton est rangé ici et ne sort jamais de `shared/api`. */
export async function login(email: string, password: string, fetchImpl: typeof fetch = fetch): Promise<LoginResult> {
  const dto = await apiPost<LoginDto>('/auth/login', { email, password }, fetchImpl)
  setToken(dto.access_token)
  return { account: toAccount(dto.account), expiresAt: new Date(dto.expires_at) }
}

export async function getMe(fetchImpl: typeof fetch = fetch): Promise<Account> {
  return toAccount(await apiGet<AccountDto>('/auth/me', fetchImpl))
}

/** Ferme la session : le jeton est sans état (ADR-009), l'effacer suffit. */
export function logout(): void {
  clearToken()
}

// --- Mot de passe oublié (US-010) ---

type MessageDto = { detail: string }

/** Demande un lien de réinitialisation ; la réponse est la même que le compte existe ou non. */
export async function forgotPassword(email: string, fetchImpl: typeof fetch = fetch): Promise<string> {
  return (await apiPost<MessageDto>('/auth/forgot-password', { email }, fetchImpl)).detail
}

export async function resetPassword(token: string, password: string, fetchImpl: typeof fetch = fetch): Promise<string> {
  return (await apiPost<MessageDto>('/auth/reset-password', { token, password }, fetchImpl)).detail
}
