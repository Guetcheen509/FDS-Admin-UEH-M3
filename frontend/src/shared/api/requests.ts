import { apiGet, apiPost } from './http'

// --- Formes du serveur : ne quittent jamais ce segment. ---

type DocumentTypeDto = { id: number; label: string; delay_days: number; requires_study_year: boolean }
type SubmitRequestDto = { document_type_id: number; study_year: string | null }
type SubmittedRequestDto = { id: number; ticket: string; status: string; study_year: string | null; submitted_at: string }

// --- Types du frontend. ---

export type DocumentType = { id: number; label: string; delayDays: number; requiresStudyYear: boolean }
export type SubmitRequestInput = { documentTypeId: number; studyYear: string | null }
export type SubmittedRequest = { id: number; ticket: string; status: string; studyYear: string | null; submittedAt: Date }

export function toDocumentType(dto: DocumentTypeDto): DocumentType {
  return { id: dto.id, label: dto.label, delayDays: dto.delay_days, requiresStudyYear: dto.requires_study_year }
}

export function toSubmittedRequest(dto: SubmittedRequestDto): SubmittedRequest {
  return {
    id: dto.id,
    ticket: dto.ticket,
    status: dto.status,
    studyYear: dto.study_year,
    submittedAt: new Date(dto.submitted_at),
  }
}

export async function getDocumentTypes(fetchImpl: typeof fetch = fetch): Promise<DocumentType[]> {
  return (await apiGet<DocumentTypeDto[]>('/document-types', fetchImpl)).map(toDocumentType)
}

export async function getStudyYears(fetchImpl: typeof fetch = fetch): Promise<string[]> {
  return apiGet<string[]>('/study-years', fetchImpl)
}

export async function submitRequest(input: SubmitRequestInput, fetchImpl: typeof fetch = fetch): Promise<SubmittedRequest> {
  const body: SubmitRequestDto = { document_type_id: input.documentTypeId, study_year: input.studyYear }
  return toSubmittedRequest(await apiPost<SubmittedRequestDto>('/requests', body, fetchImpl))
}
