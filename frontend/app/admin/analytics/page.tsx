'use client'

import { useState, useEffect, useCallback } from 'react'
import { useUser } from '@/hooks/useUser'
import { analyticsService } from '@/services/analytics'
import { AppShell } from '@/components/layout/AppShell'
import { StatCard } from '@/components/admin/StatCard'
import { Spinner } from '@/components/ui/Spinner'
import { cn } from '@/lib/utils'
import {
  Ticket,
  CheckCircle,
  Clock,
  Star,
  Bot,
  MessageSquare,
} from 'lucide-react'
import type { DashboardMetrics } from '@/types'

type TimeRange = '7d' | '30d' | '90d'

const rangeOptions: { label: string; value: TimeRange }[] = [
  { label: '7 days', value: '7d' },
  { label: '30 days', value: '30d' },
  { label: '90 days', value: '90d' },
]

export default function AdminAnalyticsPage() {
  const { user, loading: userLoading, logout } = useUser('admin')
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [range, setRange] = useState<TimeRange>('30d')

  const fetchMetrics = useCallback(async (r: TimeRange) => {
    setLoading(true)
    setError(null)
    try {
      const data = await analyticsService.getMetrics({ range: r })
      setMetrics(data)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to load analytics'
      setError(message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    if (user) fetchMetrics(range)
  }, [user, range, fetchMetrics])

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
            <h1 className="text-xl font-semibold text-text-primary">Analytics</h1>
            <p className="text-sm text-text-muted mt-0.5">Performance metrics and insights</p>
          </div>
          <div className="flex items-center gap-1 bg-white border border-border rounded-lg p-1">
            {rangeOptions.map((opt) => (
              <button
                key={opt.value}
                onClick={() => setRange(opt.value)}
                className={cn(
                  'px-3 py-1.5 text-sm font-medium rounded-md transition-colors duration-150',
                  range === opt.value
                    ? 'bg-brand text-white'
                    : 'text-text-muted hover:text-text-primary',
                )}
              >
                {opt.label}
              </button>
            ))}
          </div>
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
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
              <StatCard
                title="Total Tickets"
                value={metrics.total_tickets}
                icon={Ticket}
                trend={{ value: 12, label: 'vs last period' }}
              />
              <StatCard
                title="Resolved Today"
                value={metrics.resolved_today}
                icon={CheckCircle}
                variant="success"
                trend={{ value: 8, label: 'vs last period' }}
              />
              <StatCard
                title="Avg Resolution (hrs)"
                value={metrics.avg_resolution_time_hours.toFixed(1)}
                icon={Clock}
                trend={{ value: -5, label: 'vs last period' }}
              />
              <StatCard
                title="CSAT Score"
                value={`${(metrics.csat_score * 100).toFixed(0)}%`}
                icon={Star}
                variant="success"
                trend={{ value: 3, label: 'vs last period' }}
              />
              <StatCard
                title="AI Resolution Rate"
                value={`${(metrics.ai_resolution_rate * 100).toFixed(0)}%`}
                icon={Bot}
                variant="brand"
                trend={{ value: 15, label: 'vs last period' }}
              />
              <StatCard
                title="Active Conversations"
                value={metrics.active_conversations}
                icon={MessageSquare}
                trend={{ value: 2, label: 'vs last period' }}
              />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <div className="bg-white border border-border rounded-lg p-5">
                <h3 className="text-sm font-semibold text-text-primary mb-4">Ticket Volume Trend</h3>
                <div className="h-48 bg-bg rounded-lg flex items-center justify-center">
                  <p className="text-sm text-text-muted">Chart coming soon</p>
                </div>
              </div>
              <div className="bg-white border border-border rounded-lg p-5">
                <h3 className="text-sm font-semibold text-text-primary mb-4">Resolution Rate Over Time</h3>
                <div className="h-48 bg-bg rounded-lg flex items-center justify-center">
                  <p className="text-sm text-text-muted">Chart coming soon</p>
                </div>
              </div>
              <div className="bg-white border border-border rounded-lg p-5">
                <h3 className="text-sm font-semibold text-text-primary mb-4">CSAT Trend</h3>
                <div className="h-48 bg-bg rounded-lg flex items-center justify-center">
                  <p className="text-sm text-text-muted">Chart coming soon</p>
                </div>
              </div>
              <div className="bg-white border border-border rounded-lg p-5">
                <h3 className="text-sm font-semibold text-text-primary mb-4">Agent Performance</h3>
                <div className="h-48 bg-bg rounded-lg flex items-center justify-center">
                  <p className="text-sm text-text-muted">Chart coming soon</p>
                </div>
              </div>
            </div>
          </>
        )}
      </div>
    </AppShell>
  )
}
