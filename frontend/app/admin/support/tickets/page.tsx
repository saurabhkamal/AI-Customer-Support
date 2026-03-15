'use client'

import { useUser } from '@/hooks/useUser'
import { useTickets } from '@/hooks/useTickets'
import { AppShell } from '@/components/layout/AppShell'
import { TicketList } from '@/components/tickets/TicketList'
import { Spinner } from '@/components/ui/Spinner'
import { EmptyState } from '@/components/ui/EmptyState'
import { Ticket } from 'lucide-react'

export default function AdminSupportTicketsPage() {
  const { user, loading: authLoading, logout } = useUser('admin')
  const { tickets, loading, error } = useTickets()

  if (authLoading || !user) return null

  return (
    <AppShell user={user} onLogout={logout}>
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-text-primary">Support Tickets</h1>
          <p className="text-sm text-text-muted mt-1">All customer support tickets across agents</p>
        </div>

        {loading && (
          <div className="flex items-center justify-center py-20">
            <Spinner size="lg" />
          </div>
        )}

        {error && !loading && (
          <EmptyState
            icon={Ticket}
            title="Failed to load tickets"
            description={error}
          />
        )}

        {!loading && !error && (
          <TicketList tickets={tickets} />
        )}
      </div>
    </AppShell>
  )
}
