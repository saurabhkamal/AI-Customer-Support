'use client'

import { useState, useEffect } from 'react'
import { useUser } from '@/hooks/useUser'
import { adminService, UpdateAgentPayload } from '@/services/admin'
import { AppShell } from '@/components/layout/AppShell'
import { Modal } from '@/components/ui/Modal'
import { Select } from '@/components/ui/Select'
import { Input } from '@/components/ui/Input'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Spinner } from '@/components/ui/Spinner'
import { EmptyState } from '@/components/ui/EmptyState'
import { Users, Edit } from 'lucide-react'
import { AGENT_STATUS_LABELS } from '@/lib/constants'
import { formatDate, cn } from '@/lib/utils'
import type { Agent } from '@/types'

type StatusFilter = 'all' | 'available' | 'busy' | 'offline'

const statusBadge: Record<string, 'default' | 'success' | 'warning' | 'error' | 'brand'> = {
  available: 'success',
  busy: 'warning',
  offline: 'default',
}

const statusOptions = [
  { value: 'available', label: 'Available' },
  { value: 'busy', label: 'Busy' },
  { value: 'offline', label: 'Offline' },
]

const filterTabs: { label: string; value: StatusFilter }[] = [
  { label: 'All', value: 'all' },
  { label: 'Available', value: 'available' },
  { label: 'Busy', value: 'busy' },
  { label: 'Offline', value: 'offline' },
]

export default function AdminAgentsPage() {
  const { user, loading: userLoading, logout } = useUser('admin')
  const [agents, setAgents] = useState<Agent[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [filter, setFilter] = useState<StatusFilter>('all')
  const [editAgent, setEditAgent] = useState<Agent | null>(null)
  const [editStatus, setEditStatus] = useState('')
  const [editSkills, setEditSkills] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [formError, setFormError] = useState<string | null>(null)

  useEffect(() => {
    if (!user) return
    adminService.getAgents()
      .then((data) => setAgents(Array.isArray(data) ? data : []))
      .catch((err: unknown) => {
        const message = err instanceof Error ? err.message : 'Failed to load agents'
        setError(message)
      })
      .finally(() => setLoading(false))
  }, [user])

  const filtered = filter === 'all' ? agents : agents.filter((a) => a.status === filter)

  const openEdit = (agent: Agent) => {
    setEditAgent(agent)
    setEditStatus(agent.status)
    setEditSkills(agent.skills.join(', '))
    setFormError(null)
  }

  const handleUpdate = async () => {
    if (!editAgent) return
    setSubmitting(true)
    setFormError(null)
    try {
      const payload: UpdateAgentPayload = {
        status: editStatus as Agent['status'],
        skills: editSkills.split(',').map((s) => s.trim()).filter(Boolean),
      }
      const updated = await adminService.updateAgent(editAgent.id, payload)
      setAgents((prev) => prev.map((a) => (a.id === updated.id ? updated : a)))
      setEditAgent(null)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to update agent'
      setFormError(message)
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
        <div className="mb-6">
          <h1 className="text-xl font-semibold text-text-primary">Agents</h1>
          <p className="text-sm text-text-muted mt-0.5">Manage your support team</p>
        </div>

        {/* Filter tabs */}
        <div className="flex items-center gap-1 border-b border-border mb-4 overflow-x-auto">
          {filterTabs.map((tab) => {
            const count = tab.value === 'all'
              ? agents.length
              : agents.filter((a) => a.status === tab.value).length
            return (
              <button
                key={tab.value}
                onClick={() => setFilter(tab.value)}
                className={cn(
                  'flex items-center gap-1.5 px-3 py-2.5 text-sm font-medium border-b-2 -mb-px transition-colors duration-150 whitespace-nowrap',
                  filter === tab.value
                    ? 'text-brand border-brand'
                    : 'text-text-muted border-transparent hover:text-text-primary',
                )}
              >
                {tab.label}
                <span className={cn(
                  'text-xs rounded-full px-1.5 py-0.5 font-medium',
                  filter === tab.value ? 'bg-brand/10 text-brand' : 'bg-bg text-text-muted',
                )}>
                  {count}
                </span>
              </button>
            )
          })}
        </div>

        {loading && (
          <div className="flex items-center justify-center py-16">
            <Spinner size="lg" />
          </div>
        )}

        {!loading && error && (
          <div className="rounded-lg bg-error/10 border border-error/20 px-4 py-3">
            <p className="text-sm text-error">{error}</p>
          </div>
        )}

        {!loading && !error && filtered.length === 0 && (
          <EmptyState
            icon={Users}
            heading="No agents found"
            description={filter === 'all' ? 'No agents have been added yet.' : `No ${filter} agents.`}
          />
        )}

        {!loading && filtered.length > 0 && (
          <div className="bg-white border border-border rounded-lg overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Name</th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Email</th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Status</th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Active Tickets</th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Skills</th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Joined</th>
                  <th className="px-4 py-3" />
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {filtered.map((agent) => (
                  <tr key={agent.id} className="hover:bg-bg transition-colors duration-150">
                    <td className="px-4 py-3 font-medium text-text-primary">{agent.name}</td>
                    <td className="px-4 py-3 text-text-muted">{agent.email}</td>
                    <td className="px-4 py-3">
                      <Badge variant={statusBadge[agent.status]}>
                        {AGENT_STATUS_LABELS[agent.status]}
                      </Badge>
                    </td>
                    <td className="px-4 py-3 text-text-muted">{agent.active_tickets}</td>
                    <td className="px-4 py-3">
                      <div className="flex flex-wrap gap-1">
                        {agent.skills.slice(0, 3).map((skill) => (
                          <span key={skill} className="text-xs bg-bg border border-border rounded-full px-2 py-0.5 text-text-muted">
                            {skill}
                          </span>
                        ))}
                        {agent.skills.length > 3 && (
                          <span className="text-xs text-text-muted">+{agent.skills.length - 3}</span>
                        )}
                      </div>
                    </td>
                    <td className="px-4 py-3 text-text-muted text-xs">{formatDate(agent.created_at)}</td>
                    <td className="px-4 py-3 text-right">
                      <button
                        onClick={() => openEdit(agent)}
                        className="text-text-muted hover:text-brand transition-colors duration-150 p-1 rounded"
                      >
                        <Edit className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <Modal
        open={!!editAgent}
        onClose={() => setEditAgent(null)}
        title={`Edit Agent: ${editAgent?.name}`}
      >
        <div className="space-y-4">
          <Select
            label="Status"
            value={editStatus}
            onChange={(e) => setEditStatus(e.target.value)}
            options={statusOptions}
          />
          <Input
            label="Skills (comma-separated)"
            value={editSkills}
            onChange={(e) => setEditSkills(e.target.value)}
            placeholder="billing, technical, returns"
          />
          {formError && <p className="text-sm text-error">{formError}</p>}
          <div className="flex justify-end gap-3 pt-2">
            <Button variant="secondary" onClick={() => setEditAgent(null)}>Cancel</Button>
            <Button variant="primary" loading={submitting} onClick={handleUpdate}>Save Changes</Button>
          </div>
        </div>
      </Modal>
    </AppShell>
  )
}
