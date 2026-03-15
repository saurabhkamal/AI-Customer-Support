'use client'

import { useState } from 'react'
import { TicketCard } from './TicketCard'
import { EmptyState } from '@/components/ui/EmptyState'
import { Spinner } from '@/components/ui/Spinner'
import { Ticket } from 'lucide-react'
import { cn } from '@/lib/utils'
import type { Ticket as TicketType, TicketStatus } from '@/types'

type FilterTab = 'all' | TicketStatus

const tabs: { label: string; value: FilterTab }[] = [
  { label: 'All', value: 'all' },
  { label: 'Open', value: 'open' },
  { label: 'Pending', value: 'in_progress' },
  { label: 'Resolved', value: 'resolved' },
  { label: 'Closed', value: 'closed' },
]

interface TicketListProps {
  tickets: TicketType[]
  loading?: boolean
  error?: string | null
  onNewTicket?: () => void
}

export function TicketList({ tickets, loading, error, onNewTicket }: TicketListProps) {
  const [activeTab, setActiveTab] = useState<FilterTab>('all')

  const filtered = activeTab === 'all'
    ? tickets
    : tickets.filter((t) => t.status === activeTab)

  if (loading) {
    return (
      <div className="flex items-center justify-center py-16">
        <Spinner size="lg" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex items-center justify-center py-16">
        <p className="text-sm text-error">{error}</p>
      </div>
    )
  }

  return (
    <div>
      <div className="flex items-center gap-1 border-b border-border mb-4 overflow-x-auto">
        {tabs.map((tab) => {
          const count = tab.value === 'all'
            ? tickets.length
            : tickets.filter((t) => t.status === tab.value).length

          return (
            <button
              key={tab.value}
              onClick={() => setActiveTab(tab.value)}
              className={cn(
                'flex items-center gap-1.5 px-3 py-2.5 text-sm font-medium border-b-2 -mb-px transition-colors duration-150 whitespace-nowrap',
                activeTab === tab.value
                  ? 'text-brand border-brand'
                  : 'text-text-muted border-transparent hover:text-text-primary',
              )}
            >
              {tab.label}
              <span
                className={cn(
                  'text-xs rounded-full px-1.5 py-0.5 font-medium',
                  activeTab === tab.value ? 'bg-brand/10 text-brand' : 'bg-bg text-text-muted',
                )}
              >
                {count}
              </span>
            </button>
          )
        })}
      </div>

      {filtered.length === 0 ? (
        <EmptyState
          icon={Ticket}
          heading="No tickets found"
          description={
            activeTab === 'all'
              ? 'You have no tickets yet.'
              : `No ${activeTab.replace('_', ' ')} tickets.`
          }
          action={onNewTicket ? { label: 'New Ticket', onClick: onNewTicket } : undefined}
        />
      ) : (
        <div className="space-y-2">
          {filtered.map((ticket) => (
            <TicketCard key={ticket.id} ticket={ticket} />
          ))}
        </div>
      )}
    </div>
  )
}
