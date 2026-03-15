'use client'

import Link from 'next/link'
import { Clock, User } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { formatRelativeTime, truncate } from '@/lib/utils'
import { TICKET_STATUS_LABELS, TICKET_PRIORITY_LABELS } from '@/lib/constants'
import type { Ticket, TicketStatus, TicketPriority } from '@/types'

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

interface TicketCardProps {
  ticket: Ticket
}

export function TicketCard({ ticket }: TicketCardProps) {
  return (
    <Link href={`/tickets/${ticket.id}`}>
      <div className="bg-white border border-border rounded-lg p-4 hover:border-brand/40 transition-colors duration-150 cursor-pointer">
        <div className="flex items-start justify-between gap-3">
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-text-primary truncate">
              {truncate(ticket.subject, 80)}
            </p>
            <div className="flex items-center gap-2 mt-1.5 flex-wrap">
              <Badge variant={statusBadgeVariant[ticket.status]}>
                {TICKET_STATUS_LABELS[ticket.status]}
              </Badge>
              <Badge variant={priorityBadgeVariant[ticket.priority]}>
                {TICKET_PRIORITY_LABELS[ticket.priority]}
              </Badge>
            </div>
          </div>
          <div className="text-xs text-text-muted flex-shrink-0 flex items-center gap-1">
            <Clock className="h-3 w-3" />
            {formatRelativeTime(ticket.updated_at || ticket.created_at)}
          </div>
        </div>
        {ticket.assigned_agent && (
          <div className="mt-2 flex items-center gap-1.5 text-xs text-text-muted">
            <User className="h-3 w-3" />
            <span>{ticket.assigned_agent.name}</span>
          </div>
        )}
      </div>
    </Link>
  )
}
