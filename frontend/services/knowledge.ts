import { api } from '@/lib/api'
import type { KnowledgeDocument, KnowledgeCollection } from '@/types'

export const knowledgeService = {
  async getDocuments(params?: {
    page?: number
    limit?: number
    status?: string
    collection_id?: string
  }): Promise<KnowledgeDocument[]> {
    return api.get<KnowledgeDocument[]>('/knowledge/documents', params as Record<string, string | number | boolean | undefined>)
  },

  async getDocument(documentId: string): Promise<KnowledgeDocument> {
    return api.get<KnowledgeDocument>(`/knowledge/documents/${documentId}`)
  },

  async uploadDocument(file: File, title: string, collectionId?: string): Promise<KnowledgeDocument> {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('title', title)
    if (collectionId) formData.append('collection_id', collectionId)
    return api.upload<KnowledgeDocument>('/knowledge/documents/upload', formData)
  },

  async ingestUrl(url: string, title: string, collectionId?: string): Promise<KnowledgeDocument> {
    return api.post<KnowledgeDocument>('/knowledge/documents/ingest-url', {
      url,
      title,
      collection_id: collectionId,
    })
  },

  async deleteDocument(documentId: string): Promise<void> {
    return api.delete<void>(`/knowledge/documents/${documentId}`)
  },

  async getCollections(): Promise<KnowledgeCollection[]> {
    return api.get<KnowledgeCollection[]>('/knowledge/collections')
  },

  async getCollection(collectionId: string): Promise<KnowledgeCollection> {
    return api.get<KnowledgeCollection>(`/knowledge/collections/${collectionId}`)
  },

  async createCollection(name: string, description?: string): Promise<KnowledgeCollection> {
    return api.post<KnowledgeCollection>('/knowledge/collections', { name, description })
  },
}
