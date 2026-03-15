import { api } from '@/lib/api'
import type { Ticket, TicketStatus, TicketPriority, Message } from '@/types'

export interface CreateTicketPayload {
  subject: string
  priority: TicketPriority
  conversation_id?: string
}

export interface UpdateTicketPayload {
  status?: TicketStatus
  priority?: TicketPriority
  assigned_agent_id?: string
}

export const ticketsService = {
  async getTickets(params?: {
    status?: TicketStatus
    page?: number
    limit?: number
  }): Promise<Ticket[]> {
    return api.get<Ticket[]>('/tickets', params as Record<string, string | number | boolean | undefined>)
  },

  async getTicket(ticketId: string): Promise<Ticket> {
    return api.get<Ticket>(`/tickets/${ticketId}`)
  },

  async createTicket(payload: CreateTicketPayload): Promise<Ticket> {
    return api.post<Ticket>('/tickets', payload)
  },

  async updateTicket(ticketId: string, payload: UpdateTicketPayload): Promise<Ticket> {
    return api.patch<Ticket>(`/tickets/${ticketId}`, payload)
  },

  async closeTicket(ticketId: string): Promise<Ticket> {
    return api.patch<Ticket>(`/tickets/${ticketId}`, { status: 'closed' })
  },

  async resolveTicket(ticketId: string): Promise<Ticket> {
    return api.patch<Ticket>(`/tickets/${ticketId}`, { status: 'resolved' })
  },

  async getTicketMessages(ticketId: string): Promise<Message[]> {
    return api.get<Message[]>(`/tickets/${ticketId}/messages`)
  },

  async sendTicketMessage(ticketId: string, content: string): Promise<Message> {
    return api.post<Message>(`/tickets/${ticketId}/messages`, { content })
  },
}
