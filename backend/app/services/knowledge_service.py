from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.core.exceptions import NotFoundException
from app.repositories.knowledge_repo import (
    KnowledgeChunkRepository,
    KnowledgeCollectionRepository,
    KnowledgeDocumentRepository,
)

logger = logging.getLogger(__name__)


class KnowledgeService:
    def __init__(
        self,
        doc_repo: KnowledgeDocumentRepository,
        chunk_repo: KnowledgeChunkRepository,
        collection_repo: KnowledgeCollectionRepository,
    ):
        self.doc_repo = doc_repo
        self.chunk_repo = chunk_repo
        self.collection_repo = collection_repo

    async def list_documents(
        self, tenant_id: str, limit: int, offset: int
    ) -> list[dict]:
        return await self.doc_repo.list(tenant_id, limit, offset)

    async def upload_document(
        self,
        title: str,
        content: bytes,
        filename: str,
        collection_id: str,
        tenant_id: str,
    ) -> dict:
        """
        1. Create document record with status='pending'
        2. Call ingestion_worker.ingest_document() synchronously
        3. Return document record
        """
        from app.workers.ingestion_worker import ingest_document

        now = datetime.now(timezone.utc).isoformat()
        source_type = "pdf" if filename.lower().endswith(".pdf") else "text"
        doc_data = {
            "title": title,
            "source_type": source_type,
            "status": "pending",
            "tenant_id": tenant_id,
            "created_at": now,
            "updated_at": now,
        }
        if collection_id:
            doc_data["collection_id"] = collection_id

        doc = await self.doc_repo.create(doc_data)
        doc_id = doc["id"]

        # Ingest synchronously for MVP
        await ingest_document(doc_id, tenant_id, content, source_type=source_type)

        # Re-fetch to return updated status
        updated = await self.doc_repo.get_by_id(doc_id, tenant_id)
        return updated or doc

    async def delete_document(self, doc_id: str, tenant_id: str) -> None:
        doc = await self.doc_repo.get_by_id(doc_id, tenant_id)
        if not doc:
            raise NotFoundException("Document", doc_id)
        # Delete chunks first
        await self.chunk_repo.delete_by_document(doc_id)
        # Soft delete the document record
        await self.doc_repo.soft_delete(doc_id, tenant_id)

    async def ingest_url(
        self,
        url: str,
        title: str,
        collection_id: str,
        tenant_id: str,
    ) -> dict:
        from app.workers.ingestion_worker import ingest_url_content

        now = datetime.now(timezone.utc).isoformat()
        doc_data = {
            "title": title,
            "source_type": "url",
            "source_url": url,
            "status": "pending",
            "tenant_id": tenant_id,
            "created_at": now,
            "updated_at": now,
        }
        if collection_id:
            doc_data["collection_id"] = collection_id

        doc = await self.doc_repo.create(doc_data)
        doc_id = doc["id"]

        await ingest_url_content(doc_id, tenant_id, url)

        updated = await self.doc_repo.get_by_id(doc_id, tenant_id)
        return updated or doc

    async def list_collections(self, tenant_id: str) -> list[dict]:
        return await self.collection_repo.list(tenant_id)

    async def create_collection(
        self, name: str, description: str, tenant_id: str
    ) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        return await self.collection_repo.create(
            {
                "name": name,
                "description": description,
                "tenant_id": tenant_id,
                "document_count": 0,
                "created_at": now,
            }
        )
