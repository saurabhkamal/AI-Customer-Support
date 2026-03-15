'use client'

import { useState, useEffect, useRef } from 'react'
import { useUser } from '@/hooks/useUser'
import { knowledgeService } from '@/services/knowledge'
import { AppShell } from '@/components/layout/AppShell'
import { Modal } from '@/components/ui/Modal'
import { Input } from '@/components/ui/Input'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Spinner } from '@/components/ui/Spinner'
import { EmptyState } from '@/components/ui/EmptyState'
import { Upload, Link as LinkIcon, Trash2, BookOpen } from 'lucide-react'
import { formatDate } from '@/lib/utils'
import { DOCUMENT_STATUS_LABELS } from '@/lib/constants'
import type { KnowledgeDocument, DocumentStatus } from '@/types'

const statusVariant: Record<DocumentStatus, 'default' | 'success' | 'warning' | 'error' | 'brand'> = {
  pending: 'default',
  processing: 'warning',
  ready: 'success',
  failed: 'error',
}

export default function AdminKnowledgePage() {
  const { user, loading: userLoading, logout } = useUser('admin')
  const [documents, setDocuments] = useState<KnowledgeDocument[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [uploadModalOpen, setUploadModalOpen] = useState(false)
  const [urlModalOpen, setUrlModalOpen] = useState(false)
  const [deleteId, setDeleteId] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [formError, setFormError] = useState<string | null>(null)

  // Upload form
  const fileRef = useRef<HTMLInputElement>(null)
  const [uploadTitle, setUploadTitle] = useState('')
  const [selectedFile, setSelectedFile] = useState<File | null>(null)

  // URL form
  const [urlTitle, setUrlTitle] = useState('')
  const [urlValue, setUrlValue] = useState('')

  const fetchDocuments = () => {
    knowledgeService.getDocuments()
      .then((data) => setDocuments(Array.isArray(data) ? data : []))
      .catch((err: unknown) => {
        const message = err instanceof Error ? err.message : 'Failed to load documents'
        setError(message)
      })
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    if (user) fetchDocuments()
  }, [user])

  const handleUpload = async () => {
    if (!uploadTitle.trim() || !selectedFile) {
      setFormError('Title and file are required')
      return
    }
    setSubmitting(true)
    setFormError(null)
    try {
      await knowledgeService.uploadDocument(selectedFile, uploadTitle.trim())
      setUploadModalOpen(false)
      setUploadTitle('')
      setSelectedFile(null)
      fetchDocuments()
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Upload failed'
      setFormError(message)
    } finally {
      setSubmitting(false)
    }
  }

  const handleIngestUrl = async () => {
    if (!urlTitle.trim() || !urlValue.trim()) {
      setFormError('Title and URL are required')
      return
    }
    setSubmitting(true)
    setFormError(null)
    try {
      await knowledgeService.ingestUrl(urlValue.trim(), urlTitle.trim())
      setUrlModalOpen(false)
      setUrlTitle('')
      setUrlValue('')
      fetchDocuments()
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Ingest failed'
      setFormError(message)
    } finally {
      setSubmitting(false)
    }
  }

  const handleDelete = async (id: string) => {
    try {
      await knowledgeService.deleteDocument(id)
      setDocuments((prev) => prev.filter((d) => d.id !== id))
      setDeleteId(null)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Delete failed'
      setError(message)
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
            <h1 className="text-xl font-semibold text-text-primary">Knowledge Base</h1>
            <p className="text-sm text-text-muted mt-0.5">Manage documents for AI training</p>
          </div>
          <div className="flex gap-2">
            <Button variant="secondary" size="sm" onClick={() => { setUrlModalOpen(true); setFormError(null) }}>
              <LinkIcon className="h-4 w-4" />
              Ingest URL
            </Button>
            <Button variant="primary" size="sm" onClick={() => { setUploadModalOpen(true); setFormError(null) }}>
              <Upload className="h-4 w-4" />
              Upload Document
            </Button>
          </div>
        </div>

        {loading && (
          <div className="flex items-center justify-center py-16">
            <Spinner size="lg" />
          </div>
        )}

        {!loading && error && (
          <div className="rounded-lg bg-error/10 border border-error/20 px-4 py-3 mb-4">
            <p className="text-sm text-error">{error}</p>
          </div>
        )}

        {!loading && !error && documents.length === 0 && (
          <EmptyState
            icon={BookOpen}
            heading="No documents yet"
            description="Upload a PDF or ingest a URL to start building your knowledge base."
            action={{ label: 'Upload Document', onClick: () => setUploadModalOpen(true) }}
          />
        )}

        {!loading && documents.length > 0 && (
          <div className="bg-white border border-border rounded-lg overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Title</th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Source</th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Status</th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-text-muted uppercase tracking-wider">Created</th>
                  <th className="px-4 py-3" />
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {documents.map((doc) => (
                  <tr key={doc.id} className="hover:bg-bg transition-colors duration-150">
                    <td className="px-4 py-3 font-medium text-text-primary">{doc.title}</td>
                    <td className="px-4 py-3 text-text-muted capitalize">{doc.source_type}</td>
                    <td className="px-4 py-3">
                      <Badge variant={statusVariant[doc.status]}>
                        {DOCUMENT_STATUS_LABELS[doc.status]}
                      </Badge>
                    </td>
                    <td className="px-4 py-3 text-text-muted text-xs">{formatDate(doc.created_at)}</td>
                    <td className="px-4 py-3 text-right">
                      <button
                        onClick={() => setDeleteId(doc.id)}
                        className="text-text-muted hover:text-error transition-colors duration-150 p-1 rounded"
                        title="Delete document"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Upload modal */}
      <Modal
        open={uploadModalOpen}
        onClose={() => setUploadModalOpen(false)}
        title="Upload Document"
      >
        <div className="space-y-4">
          <Input
            label="Title"
            value={uploadTitle}
            onChange={(e) => setUploadTitle(e.target.value)}
            placeholder="Document title"
          />
          <div>
            <label className="block text-sm font-medium text-text-primary mb-1.5">File (PDF)</label>
            <input
              ref={fileRef}
              type="file"
              accept=".pdf"
              onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
              className="block w-full text-sm text-text-muted file:mr-3 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-medium file:bg-brand file:text-white hover:file:bg-brand-hover file:transition-colors file:duration-150"
            />
            {selectedFile && (
              <p className="text-xs text-text-muted mt-1">{selectedFile.name}</p>
            )}
          </div>
          {formError && <p className="text-sm text-error">{formError}</p>}
          <div className="flex justify-end gap-3 pt-2">
            <Button variant="secondary" onClick={() => setUploadModalOpen(false)}>Cancel</Button>
            <Button variant="primary" loading={submitting} onClick={handleUpload}>Upload</Button>
          </div>
        </div>
      </Modal>

      {/* URL ingest modal */}
      <Modal
        open={urlModalOpen}
        onClose={() => setUrlModalOpen(false)}
        title="Ingest URL"
      >
        <div className="space-y-4">
          <Input
            label="Title"
            value={urlTitle}
            onChange={(e) => setUrlTitle(e.target.value)}
            placeholder="Page title"
          />
          <Input
            label="URL"
            type="url"
            value={urlValue}
            onChange={(e) => setUrlValue(e.target.value)}
            placeholder="https://example.com/article"
          />
          {formError && <p className="text-sm text-error">{formError}</p>}
          <div className="flex justify-end gap-3 pt-2">
            <Button variant="secondary" onClick={() => setUrlModalOpen(false)}>Cancel</Button>
            <Button variant="primary" loading={submitting} onClick={handleIngestUrl}>Ingest</Button>
          </div>
        </div>
      </Modal>

      {/* Delete confirmation modal */}
      <Modal
        open={!!deleteId}
        onClose={() => setDeleteId(null)}
        title="Delete Document"
        size="sm"
      >
        <div>
          <p className="text-sm text-text-muted mb-5">
            Are you sure you want to delete this document? This action cannot be undone.
          </p>
          <div className="flex justify-end gap-3">
            <Button variant="secondary" onClick={() => setDeleteId(null)}>Cancel</Button>
            <Button variant="danger" onClick={() => deleteId && handleDelete(deleteId)}>Delete</Button>
          </div>
        </div>
      </Modal>
    </AppShell>
  )
}
