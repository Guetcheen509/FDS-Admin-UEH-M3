import { apiGet, apiPatch, apiPost } from './http'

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

// --- Traitement et suivi (US-005) ---

type RequestSummaryDto = {
  id: number
  ticket: string
  student_name: string
  document_type: string
  status: string
  study_year: string | null
  submitted_at: string
  next_status: string | null
}
type StatusChangeDto = { old_status: string | null; new_status: string; changed_at: string; author_role: string }
type RequestDetailDto = RequestSummaryDto & { history: StatusChangeDto[] }

export type RequestSummary = {
  id: number
  ticket: string
  studentName: string
  documentType: string
  status: string
  studyYear: string | null
  submittedAt: Date
  /** Prochain statut permis par la BLL, ou null si la demande ne peut plus avancer. */
  nextStatus: string | null
}
export type StatusChange = { oldStatus: string | null; newStatus: string; changedAt: Date; authorRole: string }
export type RequestDetail = RequestSummary & { history: StatusChange[] }

export function toRequestSummary(dto: RequestSummaryDto): RequestSummary {
  return {
    id: dto.id,
    ticket: dto.ticket,
    studentName: dto.student_name,
    documentType: dto.document_type,
    status: dto.status,
    studyYear: dto.study_year,
    submittedAt: new Date(dto.submitted_at),
    nextStatus: dto.next_status,
  }
}

export function toRequestDetail(dto: RequestDetailDto): RequestDetail {
  return {
    ...toRequestSummary(dto),
    history: dto.history.map((h) => ({
      oldStatus: h.old_status,
      newStatus: h.new_status,
      changedAt: new Date(h.changed_at),
      authorRole: h.author_role,
    })),
  }
}

export async function getRequests(status: string | null = null, fetchImpl: typeof fetch = fetch): Promise<RequestSummary[]> {
  const path = status ? `/requests?status=${encodeURIComponent(status)}` : '/requests'
  return (await apiGet<RequestSummaryDto[]>(path, fetchImpl)).map(toRequestSummary)
}

export async function getMyRequests(fetchImpl: typeof fetch = fetch): Promise<RequestSummary[]> {
  return (await apiGet<RequestSummaryDto[]>('/my-requests', fetchImpl)).map(toRequestSummary)
}

export async function getRequest(id: number, fetchImpl: typeof fetch = fetch): Promise<RequestDetail> {
  return toRequestDetail(await apiGet<RequestDetailDto>(`/requests/${id}`, fetchImpl))
}

export async function changeRequestStatus(id: number, status: string, fetchImpl: typeof fetch = fetch): Promise<RequestDetail> {
  return toRequestDetail(await apiPatch<RequestDetailDto>(`/requests/${id}/status`, { status }, fetchImpl))
}

