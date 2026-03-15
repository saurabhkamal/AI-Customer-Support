'use client'

import { useState, useEffect } from 'react'
import { useUser } from '@/hooks/useUser'
import { knowledgeService } from '@/services/knowledge'
import { AppShell } from '@/components/layout/AppShell'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Spinner } from '@/components/ui/Spinner'
import { EmptyState } from '@/components/ui/EmptyState'
import { BookOpen, Search, FileText } from 'lucide-react'
import { formatDate } from '@/lib/utils'
import type { KnowledgeCollection } from '@/types'

export default function HelpPage() {
  const { user, loading: userLoading, logout } = useUser('customer')
  const [collections, setCollections] = useState<KnowledgeCollection[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')

  useEffect(() => {
    if (!user) return
    knowledgeService.getCollections()
      .then((data) => setCollections(Array.isArray(data) ? data : []))
      .catch((err: unknown) => {
        const message = err instanceof Error ? err.message : 'Failed to load help articles'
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
          <h1 className="text-xl font-semibold text-text-primary">Help Center</h1>
          <p className="text-sm text-text-muted mt-0.5">Browse knowledge collections and articles</p>
        </div>

        <div className="mb-6 max-w-md">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-text-muted pointer-events-none" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search articles... (coming soon)"
              className="h-11 w-full rounded-lg border border-input-border pl-9 pr-3 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20 transition-colors duration-150 bg-white"
            />
          </div>
          {search && (
            <p className="text-xs text-text-muted mt-1.5 ml-1">
              Search functionality coming soon — browse collections below.
            </p>
          )}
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

        {!loading && !error && collections.length === 0 && (
          <EmptyState
            icon={BookOpen}
            heading="No help articles yet"
            description="Knowledge articles will appear here once they are published."
          />
        )}

        {!loading && !error && collections.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {collections.map((collection) => (
              <Card key={collection.id} className="p-5">
                <div className="flex items-start gap-3">
                  <div className="h-9 w-9 rounded-lg bg-brand/10 flex items-center justify-center flex-shrink-0">
                    <BookOpen className="h-5 w-5 text-brand" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-semibold text-text-primary truncate">
                      {collection.name}
                    </h3>
                    {collection.description && (
                      <p className="text-xs text-text-muted mt-0.5 line-clamp-2">
                        {collection.description}
                      </p>
                    )}
                    <div className="flex items-center gap-1 mt-2 text-xs text-text-muted">
                      <FileText className="h-3 w-3" />
                      <span>{collection.document_count} article{collection.document_count !== 1 ? 's' : ''}</span>
                      <span className="mx-1">·</span>
                      <span>{formatDate(collection.created_at)}</span>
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
