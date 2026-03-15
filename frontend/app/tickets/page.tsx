'use client'

import { useState } from 'react'
import { useUser } from '@/hooks/useUser'
import { useTickets } from '@/hooks/useTickets'
import { ticketsService } from '@/services/tickets'
import { AppShell } from '@/components/layout/AppShell'
import { TicketList } from '@/components/tickets/TicketList'
import { Modal } from '@/components/ui/Modal'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { Button } from '@/components/ui/Button'
import { Spinner } from '@/components/ui/Spinner'
import { Plus } from 'lucide-react'

const priorityOptions = [
  { value: 'low', label: 'Low' },
  { value: 'medium', label: 'Medium' },
  { value: 'high', label: 'High' },
  { value: 'urgent', label: 'Urgent' },
]

export default function TicketsPage() {
  const { user, loading: userLoading, logout } = useUser('customer')
  const { tickets, loading, error, refetch } = useTickets()
  const [modalOpen, setModalOpen] = useState(false)
  const [subject, setSubject] = useState('')
  const [priority, setPriority] = useState('medium')
  const [submitting, setSubmitting] = useState(false)
  const [submitError, setSubmitError] = useState<string | null>(null)

  const handleCreateTicket = async () => {
    if (!subject.trim()) {
      setSubmitError('Subject is required')
      return
    }
    setSubmitting(true)
    setSubmitError(null)
    try {
      await ticketsService.createTicket({
        subject: subject.trim(),
        priority: priority as 'low' | 'medium' | 'high' | 'urgent',
      })
      setModalOpen(false)
      setSubject('')
      setPriority('medium')
      refetch()
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to create ticket'
      setSubmitError(message)
    } finally {
      setSubmitting(false)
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
      <div className="p-6">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-xl font-semibold text-text-primary">My Tickets</h1>
            <p className="text-sm text-text-muted mt-0.5">Track and manage your support requests</p>
          </div>
          <Button
            variant="primary"
            size="sm"
            onClick={() => setModalOpen(true)}
          >
            <Plus className="h-4 w-4" />
            New Ticket
          </Button>
        </div>

        <TicketList
          tickets={tickets}
          loading={loading}
          error={error}
          onNewTicket={() => setModalOpen(true)}
        />
      </div>

      <Modal
        open={modalOpen}
        onClose={() => {
          setModalOpen(false)
          setSubmitError(null)
        }}
        title="Create New Ticket"
      >
        <div className="space-y-4">
          <Input
            label="Subject"
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            placeholder="Describe your issue briefly"
          />
          <Select
            label="Priority"
            value={priority}
            onChange={(e) => setPriority(e.target.value)}
            options={priorityOptions}
          />
          {submitError && (
            <p className="text-sm text-error">{submitError}</p>
          )}
          <div className="flex justify-end gap-3 pt-2">
            <Button variant="secondary" onClick={() => setModalOpen(false)}>
              Cancel
            </Button>
            <Button
              variant="primary"
              loading={submitting}
              onClick={handleCreateTicket}
            >
              Create Ticket
            </Button>
          </div>
        </div>
      </Modal>
    </AppShell>
  )
}
