'use client'

import { useState } from 'react'
import { useUser } from '@/hooks/useUser'
import { useTickets } from '@/hooks/useTickets'
import { copilotService } from '@/services/copilot'
import { AppShell } from '@/components/layout/AppShell'
import { TicketList } from '@/components/tickets/TicketList'
import { Button } from '@/components/ui/Button'
import { Spinner } from '@/components/ui/Spinner'
import { Sparkles, ChevronRight, ChevronLeft } from 'lucide-react'
import { cn } from '@/lib/utils'

export default function AgentTicketsPage() {
  const { user, loading: userLoading, logout } = useUser('agent')
  const { tickets, loading, error, refetch } = useTickets()
  const [copilotOpen, setCopilotOpen] = useState(true)
  const [selectedTicketId, setSelectedTicketId] = useState<string | null>(null)
  const [suggesting, setSuggesting] = useState(false)
  const [summarizing, setSummarizing] = useState(false)
  const [suggestion, setSuggestion] = useState<string | null>(null)
  const [summary, setSummary] = useState<string | null>(null)
  const [copilotError, setCopilotError] = useState<string | null>(null)

  const handleSuggest = async () => {
    if (!selectedTicketId) return
    setSuggesting(true)
    setCopilotError(null)
    setSuggestion(null)
    try {
      const result = await copilotService.suggestReply(selectedTicketId)
      setSuggestion(result.suggestion)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to get suggestion'
      setCopilotError(message)
    } finally {
      setSuggesting(false)
    }
  }

  const handleSummarize = async () => {
    if (!selectedTicketId) return
    setSummarizing(true)
    setCopilotError(null)
    setSummary(null)
    try {
      const result = await copilotService.summarizeTicket(selectedTicketId)
      setSummary(result.summary)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to summarize'
      setCopilotError(message)
    } finally {
      setSummarizing(false)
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
        <div className="flex-1 p-6 min-w-0 overflow-y-auto">
          <div className="mb-6">
            <h1 className="text-xl font-semibold text-text-primary">My Tickets</h1>
            <p className="text-sm text-text-muted mt-0.5">
              Manage your assigned support tickets
              {selectedTicketId && (
                <span className="text-brand ml-2">
                  · Ticket selected for Copilot
                </span>
              )}
            </p>
          </div>

          <div
            className={cn(
              'rounded-lg border border-brand/20 bg-brand/5 px-4 py-3 mb-4 text-sm text-brand',
              !copilotOpen && 'hidden',
            )}
          >
            Click any ticket below to select it for Copilot analysis.
          </div>

          <div onClick={(e) => {
            const card = (e.target as HTMLElement).closest('a[href^="/tickets/"]')
            if (card) {
              const href = card.getAttribute('href') || ''
              const id = href.split('/tickets/')[1]
              if (id) {
                setSelectedTicketId(id)
                setSuggestion(null)
                setSummary(null)
                e.preventDefault()
              }
            }
          }}>
            <TicketList
              tickets={tickets}
              loading={loading}
              error={error}
            />
          </div>
        </div>

        {/* Copilot side panel */}
        <div className={cn(
          'border-l border-border bg-white flex flex-col transition-all duration-150',
          copilotOpen ? 'w-72' : 'w-10',
        )}>
          <button
            onClick={() => setCopilotOpen(!copilotOpen)}
            className="flex items-center justify-center h-12 w-full border-b border-border text-text-muted hover:text-brand transition-colors duration-150"
            title={copilotOpen ? 'Collapse Copilot' : 'Expand Copilot'}
          >
            {copilotOpen ? (
              <ChevronRight className="h-4 w-4" />
            ) : (
              <ChevronLeft className="h-4 w-4" />
            )}
          </button>

          {copilotOpen && (
            <div className="flex-1 p-4 overflow-y-auto">
              <div className="flex items-center gap-2 mb-4">
                <Sparkles className="h-4 w-4 text-brand" />
                <h3 className="text-sm font-semibold text-text-primary">Copilot</h3>
              </div>

              {!selectedTicketId ? (
                <p className="text-xs text-text-muted">Select a ticket to use Copilot features.</p>
              ) : (
                <div className="space-y-3">
                  <Button
                    variant="secondary"
                    size="sm"
                    className="w-full"
                    loading={suggesting}
                    onClick={handleSuggest}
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

                  {copilotError && (
                    <p className="text-xs text-error">{copilotError}</p>
                  )}

                  {suggestion && (
                    <div className="bg-bg border border-border rounded-lg p-3">
                      <p className="text-xs font-medium text-text-primary mb-1">Suggested Reply</p>
                      <p className="text-xs text-text-muted leading-relaxed">{suggestion}</p>
                    </div>
                  )}

                  {summary && (
                    <div className="bg-bg border border-border rounded-lg p-3">
                      <p className="text-xs font-medium text-text-primary mb-1">Summary</p>
                      <p className="text-xs text-text-muted leading-relaxed">{summary}</p>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </AppShell>
  )
}
