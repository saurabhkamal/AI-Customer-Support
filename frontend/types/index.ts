export type UserRole = 'admin' | 'agent' | 'customer'

export interface User {
  id: string
  email: string
  name: string
  role: UserRole
  tenant_id: string
  created_at: string
}

export interface Agent {
  id: string
  user_id: string
  email: string
  name: string
  status: 'available' | 'busy' | 'offline'
  active_tickets: number
  skills: string[]
  tenant_id: string
  created_at: string
  updated_at: string
}

export interface Customer {
  id: string
  email: string
  name: string
  tenant_id: string
  created_at: string
}

export type TicketStatus = 'open' | 'in_progress' | 'resolved' | 'closed'
export type TicketPriority = 'low' | 'medium' | 'high' | 'urgent'

export interface Ticket {
  id: string
  subject: string
  status: TicketStatus
  priority: TicketPriority
  customer_id: string
  customer?: Customer
  assigned_agent_id?: string
  assigned_agent?: Agent
  conversation_id?: string
  created_at: string
  updated_at: string
  closed_at?: string
  tenant_id: string
}

export interface Message {
  id: string
  conversation_id?: string
  ticket_id?: string
  role: 'user' | 'assistant' | 'agent'
  content: string
  citations?: Citation[]
  created_at: string
}

export interface Citation {
  document_id: string
  title: string
  chunk: string
  score: number
}

export interface Conversation {
  id: string
  customer_id: string
  customer?: Customer
  status: 'open' | 'active' | 'resolved' | 'closed'
  channel: string
  created_at: string
  updated_at: string
  tenant_id: string
}

export type DocumentStatus = 'pending' | 'processing' | 'ready' | 'failed'

export interface KnowledgeDocument {
  id: string
  title: string
  source_type: 'pdf' | 'url' | 'text'
  source_url?: string
  status: DocumentStatus
  collection_id?: string
  created_at: string
  updated_at: string
  tenant_id: string
}

export interface KnowledgeCollection {
  id: string
  name: string
  description?: string
  document_count: number
  tenant_id: string
  created_at: string
}

export interface DashboardMetrics {
  total_tickets: number
  open_tickets: number
  resolved_today: number
  avg_resolution_time_hours: number
  csat_score: number
  ai_resolution_rate: number
  active_conversations: number
}

export interface AIConfig {
  model: string
  temperature: number
  max_tokens: number
  system_prompt: string
  rag_top_k: number
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
  user: User
}

export interface ApiResponse<T> {
  data: T
  meta?: { page: number; limit: number; total: number }
}

export interface PaginatedResponse<T> {
  data: T[]
  meta: { page: number; limit: number; total: number }
}
