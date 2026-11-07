import { apiGet } from './http'

// Tableau de bord du service (US-020).

type DashboardItemDto = {
  id: number
  ticket: string
  student_name: string
  document_type: string
  status: string
  submitted_at: string
  expected_expiry_at: string
}
type DashboardDto = {
  total: number
  by_status: Record<string, number>
  last_7_days: number
  last_30_days: number
  average_days_to_ready: number | null
  blocked: DashboardItemDto[]
  to_take: DashboardItemDto[]
}

export type DashboardItem = {
  id: number
  ticket: string
  studentName: string
  documentType: string
  status: string
  submittedAt: Date
  expectedExpiryAt: Date
}
export type Dashboard = {
  total: number
  byStatus: Record<string, number>
  last7Days: number
  last30Days: number
  averageDaysToReady: number | null
  blocked: DashboardItem[]
  toTake: DashboardItem[]
}

function toItem(dto: DashboardItemDto): DashboardItem {
  return {
    id: dto.id,
    ticket: dto.ticket,
    studentName: dto.student_name,
    documentType: dto.document_type,
    status: dto.status,
    submittedAt: new Date(dto.submitted_at),
    expectedExpiryAt: new Date(dto.expected_expiry_at),
  }
}

export function toDashboard(dto: DashboardDto): Dashboard {
  return {
    total: dto.total,
    byStatus: dto.by_status,
    last7Days: dto.last_7_days,
    last30Days: dto.last_30_days,
    averageDaysToReady: dto.average_days_to_ready,
    blocked: dto.blocked.map(toItem),
    toTake: dto.to_take.map(toItem),
  }
}

export async function getDashboard(fetchImpl: typeof fetch = fetch): Promise<Dashboard> {
  return toDashboard(await apiGet<DashboardDto>('/dashboard', fetchImpl))
}
