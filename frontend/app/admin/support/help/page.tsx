'use client'

import { useEffect, useState } from 'react'
import { useUser } from '@/hooks/useUser'
import { AppShell } from '@/components/layout/AppShell'
import { Card } from '@/components/ui/Card'
import { Spinner } from '@/components/ui/Spinner'
import { EmptyState } from '@/components/ui/EmptyState'
import { knowledgeService } from '@/services/knowledge'
import type { KnowledgeCollection } from '@/types'
import { BookOpen, FileText } from 'lucide-react'

export default function AdminHelpPage() {
  const { user, loading: authLoading, logout } = useUser('admin')
  const [collections, setCollections] = useState<KnowledgeCollection[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    knowledgeService
      .listCollections()
      .then(setCollections)
      .catch((e) => setError(e.message || 'Failed to load collections'))
      .finally(() => setLoading(false))
  }, [])

  if (authLoading || !user) return null

  return (
    <AppShell user={user} onLogout={logout}>
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-text-primary">Help Center</h1>
          <p className="text-sm text-text-muted mt-1">Browse the knowledge base collections</p>
        </div>

        {loading && (
          <div className="flex items-center justify-center py-20">
            <Spinner size="lg" />
          </div>
        )}

        {error && !loading && (
          <EmptyState icon={BookOpen} title="Failed to load" description={error} />
        )}

        {!loading && !error && collections.length === 0 && (
          <EmptyState
            icon={BookOpen}
            title="No collections yet"
            description="Add documents in Knowledge Base to populate the Help Center."
          />
        )}

        {!loading && !error && collections.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {collections.map((col) => (
              <Card key={col.id} className="p-5 hover:border-brand/40 transition-colors duration-150 cursor-default">
                <div className="flex items-start gap-3">
                  <div className="h-9 w-9 rounded-lg bg-brand/10 flex items-center justify-center flex-shrink-0">
                    <BookOpen className="h-5 w-5 text-brand" />
                  </div>
                  <div className="min-w-0">
                    <p className="font-semibold text-text-primary text-sm truncate">{col.name}</p>
                    {col.description && (
                      <p className="text-xs text-text-muted mt-0.5 line-clamp-2">{col.description}</p>
                    )}
                    <div className="flex items-center gap-1 mt-2">
                      <FileText className="h-3.5 w-3.5 text-text-muted" />
                      <span className="text-xs text-text-muted">{col.document_count ?? 0} documents</span>
                    </div>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  )
}
