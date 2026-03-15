'use client'

import { useState, useEffect } from 'react'
import { useUser } from '@/hooks/useUser'
import { ticketsService } from '@/services/tickets'
import { AppShell } from '@/components/layout/AppShell'
import { StatCard } from '@/components/admin/StatCard'
import { TicketCard } from '@/components/tickets/TicketCard'
import { Card } from '@/components/ui/Card'
import { Spinner } from '@/components/ui/Spinner'
import { EmptyState } from '@/components/ui/EmptyState'
import { Ticket, CheckCircle, AlertTriangle } from 'lucide-react'
import type { Ticket as TicketType } from '@/types'

export default function AgentDashboardPage() {
  const { user, loading: userLoading, logout } = useUser('agent')
  const [openTickets, setOpenTickets] = useState<TicketType[]>([])
  const [resolvedToday, setResolvedToday] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!user) return
    Promise.all([
      ticketsService.getTickets({ status: 'open' }),
      ticketsService.getTickets({ status: 'resolved' }),
    ])
      .then(([open, resolved]) => {
        const openList = Array.isArray(open) ? open : []
        const resolvedList = Array.isArray(resolved) ? resolved : []
        setOpenTickets(openList)

        const today = new Date().toDateString()
        const todayResolved = resolvedList.filter((t) => {
          return t.closed_at
            ? new Date(t.closed_at).toDateString() === today
            : new Date(t.updated_at).toDateString() === today
        })
        setResolvedToday(todayResolved.length)
      })
      .catch((err: unknown) => {
        const message = err instanceof Error ? err.message : 'Failed to load dashboard'
        setError(message)
      })
      .finally(() => setLoading(false))
  }, [user])

  if (userLoading) {
    return (
      <div className="min-h-screen bg-bg flex items-center justify-center">
        <Spinner size="lg" />
      </div>
    )
  }

  if (!user) return null

  const urgentTickets = openTickets.filter((t) => t.priority === 'urgent' || t.priority === 'high')

  return (
    <AppShell user={user} onLogout={logout}>
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-xl font-semibold text-text-primary">
            Welcome back, {user.name.split(' ')[0]}
          </h1>
          <p className="text-sm text-text-muted mt-0.5">Here&apos;s your support queue overview</p>
        </div>

        {loading && (
          <div className="flex items-center justify-center py-16">
            <Spinner size="lg" />
          </div>
        )}

        {!loading && error && (
          <div className="rounded-lg bg-error/10 border border-error/20 px-4 py-3 mb-6">
            <p className="text-sm text-error">{error}</p>
          </div>
        )}

        {!loading && (
          <>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
              <StatCard
                title="Assigned Open Tickets"
                value={openTickets.length}
                icon={Ticket}
                variant="warning"
              />
              <StatCard
                title="Resolved Today"
                value={resolvedToday}
                icon={CheckCircle}
                variant="success"
              />
            </div>

            {urgentTickets.length > 0 && (
              <Card className="mb-6 border-warning/30 bg-warning/5">
                <div className="flex items-center gap-2 mb-3">
                  <AlertTriangle className="h-4 w-4 text-warning" />
                  <h2 className="text-sm font-semibold text-text-primary">
                    Escalation Alerts ({urgentTickets.length})
                  </h2>
                </div>
                <div className="space-y-2">
                  {urgentTickets.slice(0, 3).map((ticket) => (
                    <TicketCard key={ticket.id} ticket={ticket} />
                  ))}
                </div>
              </Card>
            )}

            <div>
              <h2 className="text-base font-semibold text-text-primary mb-3">
                Assigned Tickets ({openTickets.length})
              </h2>
              {openTickets.length === 0 ? (
                <EmptyState
                  icon={CheckCircle}
                  heading="All caught up"
                  description="You have no open tickets assigned to you right now."
                />
              ) : (
                <div className="space-y-2">
                  {openTickets.map((ticket) => (
                    <TicketCard key={ticket.id} ticket={ticket} />
                  ))}
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </AppShell>
  )
}
