import { apiPost } from './http'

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
