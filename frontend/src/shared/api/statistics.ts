import { apiGet, apiGetBlob } from './http'
import { filtersToQuery, type RequestFilters } from './requests'

// Statistiques et rapport du responsable (US-025).

type StatisticsDto = {
  total: number
  by_status: Record<string, number>
  average_days_to_ready: number | null
  late: number
  ratings: number
  satisfied_percent: number | null
}

export type Statistics = {
  total: number
  byStatus: Record<string, number>
  averageDaysToReady: number | null
  late: number
  ratings: number
  satisfiedPercent: number | null
}
export type StatisticsFilters = Pick<RequestFilters, 'typeId' | 'from' | 'to'>

export function toStatistics(dto: StatisticsDto): Statistics {
  return {
    total: dto.total,
    byStatus: dto.by_status,
    averageDaysToReady: dto.average_days_to_ready,
    late: dto.late,
    ratings: dto.ratings,
    satisfiedPercent: dto.satisfied_percent,
  }
}

export async function getStatistics(filters: StatisticsFilters = {}, fetchImpl: typeof fetch = fetch): Promise<Statistics> {
  return toStatistics(await apiGet<StatisticsDto>(`/statistics${filtersToQuery(filters)}`, fetchImpl))
}

export async function getStatisticsReport(filters: StatisticsFilters = {}, fetchImpl: typeof fetch = fetch): Promise<Blob> {
  return apiGetBlob(`/statistics.csv${filtersToQuery(filters)}`, fetchImpl)
}
