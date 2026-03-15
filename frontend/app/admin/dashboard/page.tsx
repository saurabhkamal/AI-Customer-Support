'use client'

import { useState, useEffect } from 'react'
import { useUser } from '@/hooks/useUser'
import { analyticsService } from '@/services/analytics'
import { ticketsService } from '@/services/tickets'
import { AppShell } from '@/components/layout/AppShell'
import { StatCard } from '@/components/admin/StatCard'
import { TicketCard } from '@/components/tickets/TicketCard'
import { Spinner } from '@/components/ui/Spinner'
import { Badge } from '@/components/ui/Badge'
import {
  Ticket,
  CheckCircle,
  Clock,
  MessageSquare,
  Star,
  Bot,
  TrendingUp,
} from 'lucide-react'
import { TICKET_STATUS_LABELS, TICKET_PRIORITY_LABELS } from '@/lib/constants'
import { formatDate } from '@/lib/utils'
import type { DashboardMetrics, Ticket as TicketType, TicketStatus, TicketPriority } from '@/types'

const statusBadge: Record<TicketStatus, 'default' | 'success' | 'warning' | 'error' | 'brand'> = {
  open: 'brand',
  in_progress: 'warning',
  resolved: 'success',
  closed: 'default',
}

const priorityBadge: Record<TicketPriority, 'default' | 'success' | 'warning' | 'error' | 'brand'> = {
  low: 'default',
  medium: 'warning',
  high: 'error',
  urgent: 'error',
}

export default function AdminDashboardPage() {
  const { user, loading: userLoading, logout } = useUser('admin')
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null)
  const [recentTickets, setRecentTickets] = useState<TicketType[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!user) return
    Promise.all([
      analyticsService.getDashboardMetrics(),
      ticketsService.getTickets({ limit: 10 } as Parameters<typeof ticketsService.getTickets>[0]),
    ])
      .then(([m, t]) => {
        setMetrics(m)
        setRecentTickets(Array.isArray(t) ? t.slice(0, 10) : [])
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

  return (
    <AppShell user={user} onLogout={logout}>
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-xl font-semibold text-text-primary">Dashboard</h1>
          <p className="text-sm text-text-muted mt-0.5">Overview of your support operations</p>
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

        {!loading && metrics && (
          <>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 mb-8">
              <StatCard
                title="Total Tickets"
                value={metrics.total_tickets}
                icon={Ticket}
                variant="default"
              />
              <StatCard
                title="Open Tickets"
                value={metrics.open_tickets}
                icon={TrendingUp}
                variant="warning"
              />
              <StatCard
                title="Resolved Today"
                value={metrics.resolved_today}
                icon={CheckCircle}
                variant="success"
              />
              <StatCard
                title="Avg Resolution (hrs)"
                value={metrics.avg_resolution_time_hours.toFixed(1)}
                icon={Clock}
                variant="default"
              />
              <StatCard
                title="CSAT Score"
                value={`${(metrics.csat_score * 100).toFixed(0)}%`}
                icon={Star}
                variant="success"
              />
              <StatCard
                title="AI Resolution Rate"
                value={`${(metrics.ai_resolution_rate * 100).toFixed(0)}%`}
                icon={Bot}
                variant="brand"
              />
              <StatCard
                title="Active Conversations"
                value={metrics.active_conversations}
                icon={MessageSquare}
                variant="default"
              />
            </div>

            <div>
              <h2 className="text-base font-semibold text-text-primary mb-3">Recent Tickets</h2>
              {recentTickets.length === 0 ? (
                <p className="text-sm text-text-muted">No tickets yet</p>
              ) : (
                <div className="bg-white border border-border rounded-lg overflow-hidden">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b border-border">
                        <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Subject</th>
                        <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Status</th>
                        <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Priority</th>
                        <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Created</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {recentTickets.map((ticket) => (
                        <tr key={ticket.id} className="hover:bg-bg transition-colors duration-150">
                          <td className="px-4 py-3">
                            <a
                              href={`/tickets/${ticket.id}`}
                              className="text-text-primary hover:text-brand transition-colors duration-150 font-medium"
                            >
                              {ticket.subject}
                            </a>
                          </td>
                          <td className="px-4 py-3">
                            <Badge variant={statusBadge[ticket.status]}>
                              {TICKET_STATUS_LABELS[ticket.status]}
                            </Badge>
                          </td>
                          <td className="px-4 py-3">
                            <Badge variant={priorityBadge[ticket.priority]}>
                              {TICKET_PRIORITY_LABELS[ticket.priority]}
                            </Badge>
                          </td>
                          <td className="px-4 py-3 text-text-muted text-xs">
                            {formatDate(ticket.created_at)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </AppShell>
  )
}
