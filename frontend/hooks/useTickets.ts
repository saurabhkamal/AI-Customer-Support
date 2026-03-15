'use client'

import { useState, useEffect, useCallback } from 'react'
import { ticketsService } from '@/services/tickets'
import type { Ticket, TicketStatus } from '@/types'

export function useTickets(status?: TicketStatus) {
  const [tickets, setTickets] = useState<Ticket[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchTickets = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await ticketsService.getTickets(status ? { status } : undefined)
      setTickets(Array.isArray(data) ? data : [])
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to load tickets'
      setError(message)
    } finally {
      setLoading(false)
    }
  }, [status])

  useEffect(() => {
    fetchTickets()
  }, [fetchTickets])

  return { tickets, loading, error, refetch: fetchTickets }
}
