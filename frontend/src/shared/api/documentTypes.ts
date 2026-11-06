import { apiGet, apiPatch, apiPost } from './http'

// Gestion des types de documents par le responsable (US-016).

type AdminDocumentTypeDto = { id: number; label: string; delay_days: number; requires_study_year: boolean; active: boolean }

export type AdminDocumentType = { id: number; label: string; delayDays: number; requiresStudyYear: boolean; active: boolean }
export type DocumentTypeInput = { label: string; delayDays: number; requiresStudyYear: boolean }
export type DocumentTypeChanges = Partial<DocumentTypeInput & { active: boolean }>

export function toAdminDocumentType(dto: AdminDocumentTypeDto): AdminDocumentType {
  return { id: dto.id, label: dto.label, delayDays: dto.delay_days, requiresStudyYear: dto.requires_study_year, active: dto.active }
}

function toBody(changes: DocumentTypeChanges): Record<string, unknown> {
  const body: Record<string, unknown> = {}
  if (changes.label !== undefined) body.label = changes.label
  if (changes.delayDays !== undefined) body.delay_days = changes.delayDays
  if (changes.requiresStudyYear !== undefined) body.requires_study_year = changes.requiresStudyYear
  if (changes.active !== undefined) body.active = changes.active
  return body
}

export async function getAdminDocumentTypes(fetchImpl: typeof fetch = fetch): Promise<AdminDocumentType[]> {
  return (await apiGet<AdminDocumentTypeDto[]>('/admin/document-types', fetchImpl)).map(toAdminDocumentType)
}

export async function createDocumentType(input: DocumentTypeInput, fetchImpl: typeof fetch = fetch): Promise<AdminDocumentType> {
  return toAdminDocumentType(await apiPost<AdminDocumentTypeDto>('/admin/document-types', toBody(input), fetchImpl))
}

export async function updateDocumentType(id: number, changes: DocumentTypeChanges, fetchImpl: typeof fetch = fetch): Promise<AdminDocumentType> {
  return toAdminDocumentType(await apiPatch<AdminDocumentTypeDto>(`/admin/document-types/${id}`, toBody(changes), fetchImpl))
}
