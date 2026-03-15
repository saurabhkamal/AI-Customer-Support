import { api } from '@/lib/api'
import type { Agent, AIConfig } from '@/types'

export interface UpdateAgentPayload {
  status?: 'available' | 'busy' | 'offline'
  skills?: string[]
}

export interface ApiKey {
  id: string
  name: string
  key_preview: string
  created_at: string
  last_used_at?: string
}

export const adminService = {
  async getAgents(params?: {
    status?: string
    page?: number
    limit?: number
  }): Promise<Agent[]> {
    return api.get<Agent[]>('/admin/agents', params as Record<string, string | number | boolean | undefined>)
  },

  async getAgent(agentId: string): Promise<Agent> {
    return api.get<Agent>(`/admin/agents/${agentId}`)
  },

  async updateAgent(agentId: string, payload: UpdateAgentPayload): Promise<Agent> {
    return api.patch<Agent>(`/admin/agents/${agentId}`, payload)
  },

  async getAIConfig(): Promise<AIConfig> {
    return api.get<AIConfig>('/admin/config/ai')
  },

  async updateAIConfig(config: Partial<AIConfig>): Promise<AIConfig> {
    return api.patch<AIConfig>('/admin/config/ai', config)
  },

  async getApiKeys(): Promise<ApiKey[]> {
    return api.get<ApiKey[]>('/admin/api-keys')
  },
}
