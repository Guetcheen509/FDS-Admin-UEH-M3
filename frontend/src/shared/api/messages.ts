import { apiGet, apiPost } from './http'

// Messages sur une demande (US-023).

type MessageDto = { id: number; author_role: string; mine: boolean; body: string; created_at: string }
type MessagesDto = { messages: MessageDto[]; can_write: boolean }

export type Message = { id: number; authorRole: string; mine: boolean; body: string; createdAt: Date }
export type MessageThread = { messages: Message[]; canWrite: boolean }

export function toMessageThread(dto: MessagesDto): MessageThread {
  return {
    canWrite: dto.can_write,
    messages: dto.messages.map((m) => ({ id: m.id, authorRole: m.author_role, mine: m.mine, body: m.body, createdAt: new Date(m.created_at) })),
  }
}

export async function getMessages(requestId: number, fetchImpl: typeof fetch = fetch): Promise<MessageThread> {
  return toMessageThread(await apiGet<MessagesDto>(`/requests/${requestId}/messages`, fetchImpl))
}

export async function postMessage(requestId: number, body: string, fetchImpl: typeof fetch = fetch): Promise<MessageThread> {
  return toMessageThread(await apiPost<MessagesDto>(`/requests/${requestId}/messages`, { body }, fetchImpl))
}
