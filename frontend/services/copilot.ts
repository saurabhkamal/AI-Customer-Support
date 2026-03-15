import { api } from '@/lib/api'

export interface SuggestReplyResponse {
  suggestion: string
  citations?: Array<{
    document_id: string
    title: string
    chunk: string
    score: number
  }>
}

export interface SummarizeResponse {
  summary: string
}

export const copilotService = {
  async suggestReply(ticketId: string, context?: string): Promise<SuggestReplyResponse> {
    return api.post<SuggestReplyResponse>('/copilot/suggest-reply', {
      ticket_id: ticketId,
      context,
    })
  },

  async suggestReplyForConversation(conversationId: string, context?: string): Promise<SuggestReplyResponse> {
    return api.post<SuggestReplyResponse>('/copilot/suggest-reply', {
      conversation_id: conversationId,
      context,
    })
  },

  async summarizeTicket(ticketId: string): Promise<SummarizeResponse> {
    return api.post<SummarizeResponse>('/copilot/summarize', {
      ticket_id: ticketId,
    })
  },

  async summarizeConversation(conversationId: string): Promise<SummarizeResponse> {
    return api.post<SummarizeResponse>('/copilot/summarize', {
      conversation_id: conversationId,
    })
  },

  async searchKnowledge(query: string): Promise<SuggestReplyResponse> {
    return api.post<SuggestReplyResponse>('/copilot/search', { query })
  },
}
