'use client'

import { useState, useEffect, useCallback } from 'react'
import { useParams } from 'next/navigation'
import { useUser } from '@/hooks/useUser'
import { ticketsService } from '@/services/tickets'
import { copilotService } from '@/services/copilot'
import { AppShell } from '@/components/layout/AppShell'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Textarea } from '@/components/ui/Textarea'
import { Spinner } from '@/components/ui/Spinner'
import { MessageBubble } from '@/components/chat/MessageBubble'
import { ChevronRight, Sparkles, BookOpen } from 'lucide-react'
import { TICKET_STATUS_LABELS, TICKET_PRIORITY_LABELS } from '@/lib/constants'
import { formatDate, cn } from '@/lib/utils'
import type { Ticket, Message, TicketStatus, TicketPriority } from '@/types'

const statusBadgeVariant: Record<TicketStatus, 'default' | 'success' | 'warning' | 'error' | 'brand'> = {
  open: 'brand',
  in_progress: 'warning',
  resolved: 'success',
  closed: 'default',
}

const priorityBadgeVariant: Record<TicketPriority, 'default' | 'success' | 'warning' | 'error' | 'brand'> = {
  low: 'default',
  medium: 'warning',
  high: 'error',
  urgent: 'error',
}

export default function TicketDetailPage() {
  const params = useParams()
  const ticketId = params.id as string
  const { user, loading: userLoading, logout } = useUser()
  const [ticket, setTicket] = useState<Ticket | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [reply, setReply] = useState('')
  const [sending, setSending] = useState(false)
  const [copilotOpen, setCopilotOpen] = useState(true)
  const [suggesting, setSuggesting] = useState(false)
  const [summarizing, setSummarizing] = useState(false)
  const [summary, setSummary] = useState<string | null>(null)

  const fetchTicket = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [t, msgs] = await Promise.all([
        ticketsService.getTicket(ticketId),
        ticketsService.getTicketMessages(ticketId),
      ])
      setTicket(t)
      setMessages(Array.isArray(msgs) ? msgs : [])
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to load ticket'
      setError(message)
    } finally {
      setLoading(false)
    }
  }, [ticketId])

  useEffect(() => {
    if (user) fetchTicket()
  }, [user, fetchTicket])

  const handleSend = async () => {
    if (!reply.trim() || sending) return
    setSending(true)
    try {
      const msg = await ticketsService.sendTicketMessage(ticketId, reply.trim())
      setMessages((prev) => [...prev, msg])
      setReply('')
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to send reply'
      setError(message)
    } finally {
      setSending(false)
    }
  }

  const handleStatusChange = async (status: TicketStatus) => {
    if (!ticket) return
    try {
      const updated = await ticketsService.updateTicket(ticketId, { status })
      setTicket(updated)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to update ticket'
      setError(message)
    }
  }

  const handleSuggestReply = async () => {
    setSuggesting(true)
    try {
      const result = await copilotService.suggestReply(ticketId)
      setReply(result.suggestion)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to get suggestion'
      setError(message)
    } finally {
      setSuggesting(false)
    }
  }

  const handleSummarize = async () => {
    setSummarizing(true)
    setSummary(null)
    try {
      const result = await copilotService.summarizeTicket(ticketId)
      setSummary(result.summary)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to summarize'
      setError(message)
    } finally {
      setSummarizing(false)
    }
  }

  const isAgentOrAdmin = user?.role === 'agent' || user?.role === 'admin'

  if (userLoading || loading) {
    return (
      <div className="min-h-screen bg-bg flex items-center justify-center">
        <Spinner size="lg" />
      </div>
    )
  }

  if (!user) return null

  if (error && !ticket) {
    return (
      <AppShell user={user} onLogout={logout}>
        <div className="p-6">
          <p className="text-sm text-error">{error}</p>
        </div>
      </AppShell>
    )
  }

  return (
    <AppShell user={user} onLogout={logout}>
      <div className={cn('flex h-full', isAgentOrAdmin && copilotOpen ? 'gap-0' : '')}>
        <div className="flex-1 flex flex-col min-w-0 p-6">
          {/* Breadcrumb */}
          <div className="flex items-center gap-1 text-sm text-text-muted mb-4">
            <span>Tickets</span>
            <ChevronRight className="h-3.5 w-3.5" />
            <span className="text-text-primary font-medium truncate">{ticket?.subject}</span>
          </div>

          {ticket && (
            <div className="bg-white border border-border rounded-lg p-5 mb-4">
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1 min-w-0">
                  <h1 className="text-lg font-semibold text-text-primary">{ticket.subject}</h1>
                  <div className="flex items-center gap-2 mt-2 flex-wrap">
                    <Badge variant={statusBadgeVariant[ticket.status]}>
                      {TICKET_STATUS_LABELS[ticket.status]}
                    </Badge>
                    <Badge variant={priorityBadgeVariant[ticket.priority]}>
                      {TICKET_PRIORITY_LABELS[ticket.priority]}
                    </Badge>
                    {ticket.assigned_agent && (
                      <span className="text-xs text-text-muted">
                        Assigned to: {ticket.assigned_agent.name}
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-text-muted mt-1.5">
                    Created {formatDate(ticket.created_at)}
                  </p>
                </div>
                {isAgentOrAdmin && (
                  <div className="flex gap-2 flex-shrink-0">
                    {ticket.status !== 'resolved' && (
                      <Button
                        variant="secondary"
                        size="sm"
                        onClick={() => handleStatusChange('resolved')}
                      >
                        Resolve
                      </Button>
                    )}
                    {ticket.status !== 'closed' && (
                      <Button
                        variant="danger"
                        size="sm"
                        onClick={() => handleStatusChange('closed')}
                      >
                        Close
                      </Button>
                    )}
                  </div>
                )}
              </div>
            </div>
          )}

          {error && (
            <div className="rounded-lg bg-error/10 border border-error/20 px-3 py-2 mb-4">
              <p className="text-sm text-error">{error}</p>
            </div>
          )}

          {/* Message thread */}
          <div className="flex-1 bg-white border border-border rounded-lg overflow-hidden flex flex-col min-h-0">
            <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
              {messages.length === 0 ? (
                <p className="text-sm text-text-muted text-center py-8">No messages yet</p>
              ) : (
                messages.map((msg) => (
                  <MessageBubble key={msg.id} message={msg} />
                ))
              )}
            </div>

            <div className="border-t border-border p-4">
              <Textarea
                value={reply}
                onChange={(e) => setReply(e.target.value)}
                placeholder="Write a reply..."
                className="min-h-[80px] mb-3"
              />
              <div className="flex items-center justify-between">
                {isAgentOrAdmin && (
                  <Button
                    variant="tertiary"
                    size="sm"
                    onClick={() => setCopilotOpen(!copilotOpen)}
                  >
                    <BookOpen className="h-4 w-4" />
                    {copilotOpen ? 'Hide' : 'Show'} Copilot
                  </Button>
                )}
                <div className="ml-auto">
                  <Button
                    variant="primary"
                    size="sm"
                    loading={sending}
                    onClick={handleSend}
                    disabled={!reply.trim()}
                  >
                    Send Reply
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Copilot panel */}
        {isAgentOrAdmin && copilotOpen && (
          <div className="w-72 border-l border-border bg-white flex flex-col p-4 gap-4">
            <h3 className="font-semibold text-text-primary text-sm flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-brand" />
              Copilot
            </h3>

            <div className="space-y-2">
              <Button
                variant="secondary"
                size="sm"
                className="w-full"
                loading={suggesting}
                onClick={handleSuggestReply}
              >
                Suggest Reply
              </Button>
              <Button
                variant="secondary"
                size="sm"
                className="w-full"
                loading={summarizing}
                onClick={handleSummarize}
              >
                Summarize Ticket
              </Button>
            </div>

            {summary && (
              <div className="bg-bg border border-border rounded-lg p-3">
                <p className="text-xs font-medium text-text-primary mb-1">Summary</p>
                <p className="text-xs text-text-muted leading-relaxed">{summary}</p>
              </div>
            )}
          </div>
        )}
      </div>
    </AppShell>
  )
}
