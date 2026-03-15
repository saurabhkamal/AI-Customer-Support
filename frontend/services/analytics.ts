import { api } from '@/lib/api'
import type { DashboardMetrics } from '@/types'

export interface AnalyticsParams {
  range?: '7d' | '30d' | '90d'
  start_date?: string
  end_date?: string
}

export interface TicketTrendData {
  date: string
  open: number
  resolved: number
  closed: number
}

export interface AgentPerformance {
  agent_id: string
  agent_name: string
  tickets_resolved: number
  avg_resolution_time_hours: number
  csat_score: number
}

export const analyticsService = {
  async getDashboardMetrics(): Promise<DashboardMetrics> {
    return api.get<DashboardMetrics>('/analytics/dashboard')
  },

  async getMetrics(params?: AnalyticsParams): Promise<DashboardMetrics> {
    return api.get<DashboardMetrics>('/analytics/metrics', params as Record<string, string | number | boolean | undefined>)
  },

  async getTicketTrends(params?: AnalyticsParams): Promise<TicketTrendData[]> {
    return api.get<TicketTrendData[]>('/analytics/tickets/trends', params as Record<string, string | number | boolean | undefined>)
  },

  async getAgentPerformance(params?: AnalyticsParams): Promise<AgentPerformance[]> {
    return api.get<AgentPerformance[]>('/analytics/agents/performance', params as Record<string, string | number | boolean | undefined>)
  },
}
