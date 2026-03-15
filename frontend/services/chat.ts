import { api } from '@/lib/api'
import { WS_BASE_URL } from '@/lib/constants'
import type { Message, Conversation } from '@/types'

export const chatService = {
  async getHistory(conversationId: string, limit?: number, offset?: number): Promise<Message[]> {
    return api.get<Message[]>(`/conversations/${conversationId}/messages`, {
      limit,
      offset,
    })
  },

  async sendMessage(conversationId: string, content: string): Promise<Message> {
    return api.post<Message>(`/conversations/${conversationId}/messages`, { content })
  },

  getWebSocketUrl(conversationId: string, token: string): string {
    return `${WS_BASE_URL}/ws/conversations/${conversationId}?token=${encodeURIComponent(token)}`
  },

  async createConversation(): Promise<Conversation> {
    return api.post<Conversation>('/conversations')
  },

  async getConversations(): Promise<Conversation[]> {
    return api.get<Conversation[]>('/conversations')
  },

  async getConversation(conversationId: string): Promise<Conversation> {
    return api.get<Conversation>(`/conversations/${conversationId}`)
  },
}
