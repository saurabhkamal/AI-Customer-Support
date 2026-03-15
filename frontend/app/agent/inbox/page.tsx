'use client'

import { useState, useEffect, useCallback } from 'react'
import { useUser } from '@/hooks/useUser'
import { chatService } from '@/services/chat'
import { copilotService } from '@/services/copilot'
import { AppShell } from '@/components/layout/AppShell'
import { MessageBubble } from '@/components/chat/MessageBubble'
import { Spinner } from '@/components/ui/Spinner'
import { EmptyState } from '@/components/ui/EmptyState'
import { Button } from '@/components/ui/Button'
import { Textarea } from '@/components/ui/Textarea'
import { Badge } from '@/components/ui/Badge'
import { Sparkles, MessageSquare, Send } from 'lucide-react'
import { formatRelativeTime, cn } from '@/lib/utils'
import type { Conversation, Message } from '@/types'

export default function AgentInboxPage() {
  const { user, loading: userLoading, logout } = useUser('agent')
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [selectedConv, setSelectedConv] = useState<Conversation | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [loading, setLoading] = useState(true)
  const [messagesLoading, setMessagesLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [reply, setReply] = useState('')
  const [sending, setSending] = useState(false)
  const [suggesting, setSuggesting] = useState(false)

  useEffect(() => {
    if (!user) return
    chatService.getConversations()
      .then((data) => setConversations(Array.isArray(data) ? data : []))
      .catch((err: unknown) => {
        const message = err instanceof Error ? err.message : 'Failed to load conversations'
        setError(message)
      })
      .finally(() => setLoading(false))
  }, [user])

  const loadMessages = useCallback(async (conv: Conversation) => {
    setSelectedConv(conv)
    setMessagesLoading(true)
    setMessages([])
    try {
      const msgs = await chatService.getHistory(conv.id)
      setMessages(Array.isArray(msgs) ? msgs : [])
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to load messages'
      setError(message)
    } finally {
      setMessagesLoading(false)
    }
  }, [])

  const handleSend = async () => {
    if (!reply.trim() || !selectedConv || sending) return
    setSending(true)
    try {
      const msg = await chatService.sendMessage(selectedConv.id, reply.trim())
      setMessages((prev) => [...prev, msg])
      setReply('')
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to send message'
      setError(message)
    } finally {
      setSending(false)
    }
  }

  const handleSuggest = async () => {
    if (!selectedConv) return
    setSuggesting(true)
    try {
      const result = await copilotService.suggestReplyForConversation(selectedConv.id)
      setReply(result.suggestion)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to get suggestion'
      setError(message)
    } finally {
      setSuggesting(false)
    }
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
      <div className="flex h-full">
        {/* Left panel: conversation list */}
        <div className="w-72 border-r border-border bg-white flex flex-col flex-shrink-0">
          <div className="px-4 py-3 border-b border-border">
            <h2 className="text-sm font-semibold text-text-primary">Active Conversations</h2>
            <p className="text-xs text-text-muted mt-0.5">{conversations.length} total</p>
          </div>

          {loading && (
            <div className="flex items-center justify-center py-8">
              <Spinner size="md" />
            </div>
          )}

          {!loading && conversations.length === 0 && (
            <div className="flex items-center justify-center py-8 px-4 text-center">
              <div>
                <MessageSquare className="h-8 w-8 text-text-muted mx-auto mb-2" />
                <p className="text-sm text-text-muted">No active conversations</p>
              </div>
            </div>
          )}

          <div className="flex-1 overflow-y-auto">
            {conversations.map((conv) => (
              <button
                key={conv.id}
                onClick={() => loadMessages(conv)}
                className={cn(
                  'w-full text-left px-4 py-3 border-b border-border transition-colors duration-150',
                  selectedConv?.id === conv.id ? 'bg-brand/10' : 'hover:bg-bg',
                )}
              >
                <div className="flex items-center justify-between">
                  <span className={cn(
                    'text-sm font-medium truncate',
                    selectedConv?.id === conv.id ? 'text-brand' : 'text-text-primary',
                  )}>
                    {conv.customer?.name || `Customer ${conv.customer_id.slice(0, 8)}`}
                  </span>
                  <Badge variant={conv.status === 'active' ? 'success' : 'default'}>
                    {conv.status}
                  </Badge>
                </div>
                <p className="text-xs text-text-muted mt-0.5">
                  {formatRelativeTime(conv.updated_at || conv.created_at)}
                </p>
              </button>
            ))}
          </div>
        </div>

        {/* Right panel: messages */}
        <div className="flex-1 flex flex-col min-w-0">
          {!selectedConv ? (
            <div className="flex-1 flex items-center justify-center">
              <EmptyState
                icon={MessageSquare}
                heading="Select a conversation"
                description="Choose a conversation from the left panel to view messages."
              />
            </div>
          ) : (
            <>
              <div className="flex items-center justify-between px-5 py-3 border-b border-border bg-white">
                <div>
                  <h3 className="text-sm font-semibold text-text-primary">
                    {selectedConv.customer?.name || 'Customer'}
                  </h3>
                  <p className="text-xs text-text-muted">
                    via {selectedConv.channel} · {formatRelativeTime(selectedConv.created_at)}
                  </p>
                </div>
                <Button
                  variant="secondary"
                  size="sm"
                  loading={suggesting}
                  onClick={handleSuggest}
                >
                  <Sparkles className="h-4 w-4" />
                  Suggest Reply
                </Button>
              </div>

              {error && (
                <div className="mx-4 mt-3 rounded-lg bg-error/10 border border-error/20 px-3 py-2">
                  <p className="text-sm text-error">{error}</p>
                </div>
              )}

              <div className="flex-1 overflow-y-auto px-5 py-4 space-y-4">
                {messagesLoading ? (
                  <div className="flex items-center justify-center py-8">
                    <Spinner size="md" />
                  </div>
                ) : messages.length === 0 ? (
                  <p className="text-sm text-text-muted text-center py-8">No messages yet</p>
                ) : (
                  messages.map((msg) => (
                    <MessageBubble key={msg.id} message={msg} />
                  ))
                )}
              </div>

              <div className="border-t border-border p-4 bg-white">
                <Textarea
                  value={reply}
                  onChange={(e) => setReply(e.target.value)}
                  placeholder="Write a reply..."
                  className="min-h-[80px] mb-3"
                />
                <div className="flex justify-end">
                  <Button
                    variant="primary"
                    size="sm"
                    loading={sending}
                    onClick={handleSend}
                    disabled={!reply.trim()}
                  >
                    <Send className="h-4 w-4" />
                    Send
                  </Button>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </AppShell>
  )
}
