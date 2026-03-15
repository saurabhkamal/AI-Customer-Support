from __future__ import annotations

import logging

from app.core.exceptions import NotFoundException, ServiceException

logger = logging.getLogger(__name__)


class KnowledgeDocumentRepository:
    def __init__(self, db):
        self.db = db

    async def list(
        self,
        tenant_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        try:
            result = (
                self.db.table("knowledge_documents")
                .select("*")
                .eq("tenant_id", tenant_id)
                .is_("deleted_at", "null")
                .order("created_at", desc=True)
                .limit(limit)
                .offset(offset)
                .execute()
            )
            return result.data or []
        except Exception as e:
            logger.error(f"list knowledge documents failed: {e}")
            raise ServiceException(f"Failed to list documents: {e}")

    async def get_by_id(self, doc_id: str, tenant_id: str) -> dict | None:
        try:
            result = (
                self.db.table("knowledge_documents")
                .select("*")
                .eq("id", doc_id)
                .eq("tenant_id", tenant_id)
                .is_("deleted_at", "null")
                .single()
                .execute()
            )
            return result.data
        except Exception as e:
            if "PGRST116" in str(e) or "No rows" in str(e):
                return None
            logger.error(f"get_by_id document {doc_id} failed: {e}")
            raise ServiceException(f"Failed to fetch document: {e}")

    async def create(self, data: dict) -> dict:
        try:
            result = self.db.table("knowledge_documents").insert(data).execute()
            if not result.data:
                raise ServiceException("Document creation returned no data")
            return result.data[0] if isinstance(result.data, list) else result.data
        except ServiceException:
            raise
        except Exception as e:
            logger.error(f"create document failed: {e}")
            raise ServiceException(f"Failed to create document: {e}")

    async def update(self, doc_id: str, tenant_id: str, data: dict) -> dict:
        try:
            result = (
                self.db.table("knowledge_documents")
                .update(data)
                .eq("id", doc_id)
                .eq("tenant_id", tenant_id)
                .execute()
            )
            if not result.data:
                raise NotFoundException("Document", doc_id)
            return result.data[0] if isinstance(result.data, list) else result.data
        except (NotFoundException, ServiceException):
            raise
        except Exception as e:
            logger.error(f"update document {doc_id} failed: {e}")
            raise ServiceException(f"Failed to update document: {e}")

    async def soft_delete(self, doc_id: str, tenant_id: str) -> None:
        from datetime import datetime, timezone

        try:
            result = (
                self.db.table("knowledge_documents")
                .update({"deleted_at": datetime.now(timezone.utc).isoformat()})
                .eq("id", doc_id)
                .eq("tenant_id", tenant_id)
                .execute()
            )
            if not result.data:
                raise NotFoundException("Document", doc_id)
        except (NotFoundException, ServiceException):
            raise
        except Exception as e:
            logger.error(f"soft_delete document {doc_id} failed: {e}")
            raise ServiceException(f"Failed to delete document: {e}")


class KnowledgeChunkRepository:
    def __init__(self, db):
        self.db = db

    async def create_many(self, chunks: list[dict]) -> None:
        try:
            if not chunks:
                return
            self.db.table("knowledge_chunks").insert(chunks).execute()
        except Exception as e:
            logger.error(f"create_many chunks failed: {e}")
            raise ServiceException(f"Failed to insert chunks: {e}")

    async def vector_search(
        self,
        embedding: list[float],
        tenant_id: str,
        top_k: int = 5,
        collection_id: str = None,
    ) -> list[dict]:
        try:
            params = {
                "query_embedding": embedding,
                "match_tenant_id": tenant_id,
                "match_count": top_k,
            }
            if collection_id:
                params["match_collection_id"] = collection_id
            result = self.db.rpc("match_knowledge_chunks", params).execute()
            return result.data or []
        except Exception as e:
            logger.error(f"vector_search failed: {e}")
            return []

    async def delete_by_document(self, doc_id: str) -> None:
        try:
            self.db.table("knowledge_chunks").delete().eq("document_id", doc_id).execute()
        except Exception as e:
            logger.error(f"delete_by_document {doc_id} failed: {e}")
            raise ServiceException(f"Failed to delete chunks: {e}")


class KnowledgeCollectionRepository:
    def __init__(self, db):
        self.db = db

    async def list(self, tenant_id: str) -> list[dict]:
        try:
            result = (
                self.db.table("knowledge_collections")
                .select("*")
                .eq("tenant_id", tenant_id)
                .order("created_at", desc=True)
                .execute()
            )
            return result.data or []
        except Exception as e:
            logger.error(f"list collections failed: {e}")
            raise ServiceException(f"Failed to list collections: {e}")

    async def get_by_id(self, col_id: str, tenant_id: str) -> dict | None:
        try:
            result = (
                self.db.table("knowledge_collections")
                .select("*")
                .eq("id", col_id)
                .eq("tenant_id", tenant_id)
                .single()
                .execute()
            )
            return result.data
        except Exception as e:
            if "PGRST116" in str(e) or "No rows" in str(e):
                return None
            logger.error(f"get_by_id collection {col_id} failed: {e}")
            raise ServiceException(f"Failed to fetch collection: {e}")

    async def create(self, data: dict) -> dict:
        try:
            result = self.db.table("knowledge_collections").insert(data).execute()
            if not result.data:
                raise ServiceException("Collection creation returned no data")
            return result.data[0] if isinstance(result.data, list) else result.data
        except ServiceException:
            raise
        except Exception as e:
            logger.error(f"create collection failed: {e}")
            raise ServiceException(f"Failed to create collection: {e}")
