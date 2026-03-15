'use client'

import { useState, useEffect, useCallback } from 'react'
import { useUser } from '@/hooks/useUser'
import { useWebSocket } from '@/hooks/useWebSocket'
import { chatService } from '@/services/chat'
import { AppShell } from '@/components/layout/AppShell'
import { ChatWindow } from '@/components/chat/ChatWindow'
import { ChatInput } from '@/components/chat/ChatInput'
import { Button } from '@/components/ui/Button'
import { Spinner } from '@/components/ui/Spinner'
import { Users } from 'lucide-react'
import type { Message, Conversation } from '@/types'

export default function ChatPage() {
  const { user, loading: userLoading, logout } = useUser('customer')
  const [conversation, setConversation] = useState<Conversation | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [historyLoading, setHistoryLoading] = useState(false)
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [userMessageCount, setUserMessageCount] = useState(0)

  const token = typeof window !== 'undefined'
    ? localStorage.getItem('euron_access_token') || ''
    : ''

  const wsUrl = conversation
    ? chatService.getWebSocketUrl(conversation.id, token)
    : null

  const { messages: wsMessages, connected } = useWebSocket({
    url: wsUrl,
    enabled: !!conversation,
  })

  // Append WebSocket messages that aren't already in state
  useEffect(() => {
    if (wsMessages.length === 0) return
    setMessages((prev) => {
      const existingIds = new Set(prev.map((m) => m.id))
      const newMsgs = wsMessages.filter((m) => !existingIds.has(m.id))
      if (newMsgs.length === 0) return prev
      return [...prev, ...newMsgs]
    })
  }, [wsMessages])

  const initConversation = useCallback(async () => {
    setHistoryLoading(true)
    setError(null)
    try {
      const conv = await chatService.createConversation()
      setConversation(conv)
      const history = await chatService.getHistory(conv.id)
      setMessages(Array.isArray(history) ? history : [])
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to start conversation'
      setError(message)
    } finally {
      setHistoryLoading(false)
    }
  }, [])

  useEffect(() => {
    if (user) {
      initConversation()
    }
  }, [user, initConversation])

  const handleSend = async (content: string) => {
    if (!conversation || sending) return
    setSending(true)

    const tempMsg: Message = {
      id: `temp-${Date.now()}`,
      conversation_id: conversation.id,
      role: 'user',
      content,
      created_at: new Date().toISOString(),
    }

    setMessages((prev) => [...prev, tempMsg])
    setUserMessageCount((c) => c + 1)

    try {
      const sent = await chatService.sendMessage(conversation.id, content)
      setMessages((prev) =>
        prev.map((m) => (m.id === tempMsg.id ? sent : m)),
      )
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to send message'
      setError(message)
      setMessages((prev) => prev.filter((m) => m.id !== tempMsg.id))
    } finally {
      setSending(false)
    }
  }

  const handleTalkToAgent = () => {
    // In production this would escalate the conversation
    alert('An agent will be connected shortly.')
  }

  if (userLoading) {
    return (
      <div className="min-h-screen bg-bg flex items-center justify-center">
        <Spinner size="lg" />
      </div>
    )
  }

  if (!user) return null

  return (
    <AppShell user={user} onLogout={logout}>
      <div className="flex flex-col h-full">
        <div className="flex items-center justify-between px-6 py-4 border-b border-border bg-white">
          <div>
            <h1 className="text-lg font-semibold text-text-primary">Chat Support</h1>
            <p className="text-sm text-text-muted">
              {connected ? 'Connected' : 'Connecting...'}
              {' — '}AI-powered support
            </p>
          </div>
          {userMessageCount >= 3 && (
            <Button variant="secondary" size="sm" onClick={handleTalkToAgent}>
              <Users className="h-4 w-4" />
              Talk to an Agent
            </Button>
          )}
        </div>

        {error && (
          <div className="mx-4 mt-3 rounded-lg bg-error/10 border border-error/20 px-3 py-2.5">
            <p className="text-sm text-error">{error}</p>
          </div>
        )}

        <div className="flex flex-col flex-1 min-h-0">
          <ChatWindow messages={messages} loading={historyLoading} />
          <ChatInput
            onSend={handleSend}
            disabled={sending || historyLoading || !conversation}
            placeholder="Ask anything..."
          />
        </div>
      </div>
    </AppShell>
  )
}
