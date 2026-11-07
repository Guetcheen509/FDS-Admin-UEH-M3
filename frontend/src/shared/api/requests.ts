import { apiGet, apiGetBlob, apiPatch, apiPatchForm, apiPost, apiPostForm } from './http'

// --- Formes du serveur : ne quittent jamais ce segment. ---

type DocumentTypeDto = { id: number; label: string; delay_days: number; requires_study_year: boolean }
type SubmittedRequestDto = { id: number; ticket: string; status: string; study_year: string | null; submitted_at: string }

// --- Types du frontend. ---

export type DocumentType = { id: number; label: string; delayDays: number; requiresStudyYear: boolean }
export type SubmitRequestInput = { documentTypeId: number; studyYear: string | null; card: File | null; attachments: File[] }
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

/** Soumission en multipart : champs de la demande, carte d'étudiant et pièces (US-011). */
export async function submitRequest(input: SubmitRequestInput, fetchImpl: typeof fetch = fetch): Promise<SubmittedRequest> {
  const form = new FormData()
  form.append('document_type_id', String(input.documentTypeId))
  if (input.studyYear) form.append('study_year', input.studyYear)
  if (input.card) form.append('card', input.card)
  for (const file of input.attachments) form.append('attachments', file)
  return toSubmittedRequest(await apiPostForm<SubmittedRequestDto>('/requests', form, fetchImpl))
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
  can_reject?: boolean
  rejection_reason?: string | null
  can_edit?: boolean
  can_upload_final?: boolean
  archived?: boolean
}
type StatusChangeDto = { old_status: string | null; new_status: string; changed_at: string; author_role: string }
type AttachmentDto = { id: number; kind: string; filename: string; content_type: string; size: number; uploaded_at: string; deleted_at: string | null }
type RequestDetailDto = RequestSummaryDto & { history: StatusChangeDto[]; attachments?: AttachmentDto[] }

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
  /** La BLL autorise-t-elle CET utilisateur à rejeter la demande (US-012) ? */
  canReject: boolean
  rejectionReason: string | null
  /** L'étudiant peut-il encore modifier ou annuler (US-013) ? Décidé par la BLL. */
  canEdit: boolean
  /** L'agent peut-il déposer le document final (US-019) ? Décidé par la BLL. */
  canUploadFinal: boolean
  /** Close depuis plus de 6 mois : hors des listes courantes, lecture seule (US-022). */
  archived: boolean
}
export type StatusChange = { oldStatus: string | null; newStatus: string; changedAt: Date; authorRole: string }
export type Attachment = { id: number; kind: string; filename: string; size: number; uploadedAt: Date; deletedAt: Date | null }
export type RequestDetail = RequestSummary & { history: StatusChange[]; attachments: Attachment[] }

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
    canReject: dto.can_reject ?? false,
    rejectionReason: dto.rejection_reason ?? null,
    canEdit: dto.can_edit ?? false,
    canUploadFinal: dto.can_upload_final ?? false,
    archived: dto.archived ?? false,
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
    attachments: (dto.attachments ?? []).map((a) => ({
      id: a.id,
      kind: a.kind,
      filename: a.filename,
      size: a.size,
      uploadedAt: new Date(a.uploaded_at),
      deletedAt: a.deleted_at ? new Date(a.deleted_at) : null,
    })),
  }
}

/** Critères de la file (US-018) ; les dates sont des jours `AAAA-MM-JJ`, bornes incluses. */
export type RequestFilters = { status?: string | null; typeId?: number | null; text?: string; from?: string; to?: string; archived?: boolean }

export function filtersToQuery(filters: RequestFilters): string {
  const params = new URLSearchParams()
  if (filters.status) params.set('status', filters.status)
  if (filters.typeId) params.set('type', String(filters.typeId))
  if (filters.text?.trim()) params.set('q', filters.text.trim())
  if (filters.from) params.set('from', filters.from)
  if (filters.to) params.set('to', filters.to)
  if (filters.archived) params.set('archived', 'true')
  const query = params.toString()
  return query ? `?${query}` : ''
}

export async function getRequests(filters: RequestFilters = {}, fetchImpl: typeof fetch = fetch): Promise<RequestSummary[]> {
  return (await apiGet<RequestSummaryDto[]>(`/requests${filtersToQuery(filters)}`, fetchImpl)).map(toRequestSummary)
}

export async function getMyRequests(archived = false, fetchImpl: typeof fetch = fetch): Promise<RequestSummary[]> {
  const path = archived ? '/my-requests?archived=true' : '/my-requests'
  return (await apiGet<RequestSummaryDto[]>(path, fetchImpl)).map(toRequestSummary)
}

export async function getRequest(id: number, fetchImpl: typeof fetch = fetch): Promise<RequestDetail> {
  return toRequestDetail(await apiGet<RequestDetailDto>(`/requests/${id}`, fetchImpl))
}

export async function changeRequestStatus(id: number, status: string, fetchImpl: typeof fetch = fetch): Promise<RequestDetail> {
  return toRequestDetail(await apiPatch<RequestDetailDto>(`/requests/${id}/status`, { status }, fetchImpl))
}

/** Le contenu d'une pièce, avec le jeton de la session (mêmes droits que la demande). */
export async function getAttachmentFile(requestId: number, attachmentId: number, fetchImpl: typeof fetch = fetch): Promise<Blob> {
  return apiGetBlob(`/requests/${requestId}/attachments/${attachmentId}`, fetchImpl)
}

/** Rejet par l'agent, motif obligatoire (US-012). */
export async function rejectRequest(id: number, reason: string, fetchImpl: typeof fetch = fetch): Promise<RequestDetail> {
  return toRequestDetail(await apiPost<RequestDetailDto>(`/requests/${id}/reject`, { reason }, fetchImpl))
}

export type ModifyRequestInput = { documentTypeId: number; studyYear: string | null; card: File | null; attachments: File[] }

/** Modification tant que la demande est Soumise (US-013) ; fichiers facultatifs : ils remplacent les anciens. */
export async function modifyRequest(id: number, input: ModifyRequestInput, fetchImpl: typeof fetch = fetch): Promise<RequestDetail> {
  const form = new FormData()
  form.append('document_type_id', String(input.documentTypeId))
  if (input.studyYear) form.append('study_year', input.studyYear)
  if (input.card) form.append('card', input.card)
  for (const file of input.attachments) form.append('attachments', file)
  return toRequestDetail(await apiPatchForm<RequestDetailDto>(`/requests/${id}`, form, fetchImpl))
}

export async function cancelRequest(id: number, fetchImpl: typeof fetch = fetch): Promise<RequestDetail> {
  return toRequestDetail(await apiPost<RequestDetailDto>(`/requests/${id}/cancel`, {}, fetchImpl))
}

/** Dépôt du document final par l'agent, demande Prête (US-019). */
export async function uploadFinalDocument(id: number, file: File, fetchImpl: typeof fetch = fetch): Promise<RequestDetail> {
  const form = new FormData()
  form.append('file', file)
  return toRequestDetail(await apiPostForm<RequestDetailDto>(`/requests/${id}/final-document`, form, fetchImpl))
}
