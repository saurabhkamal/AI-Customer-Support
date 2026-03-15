from __future__ import annotations

import logging

from app.core.exceptions import NotFoundException, ServiceException

logger = logging.getLogger(__name__)


class ConversationRepository:
    def __init__(self, db):
        self.db = db

    async def list(
        self,
        tenant_id: str,
        status: str = None,
        customer_id: str = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[dict]:
        try:
            query = (
                self.db.table("conversations")
                .select("*")
                .eq("tenant_id", tenant_id)
                .order("created_at", desc=True)
                .limit(limit)
                .offset(offset)
            )
            if status:
                query = query.eq("status", status)
            if customer_id:
                query = query.eq("customer_id", customer_id)
            result = query.execute()
            return result.data or []
        except Exception as e:
            logger.error(f"list conversations failed: {e}")
            raise ServiceException(f"Failed to list conversations: {e}")

    async def get_by_id(self, conv_id: str, tenant_id: str) -> dict | None:
        try:
            result = (
                self.db.table("conversations")
                .select("*")
                .eq("id", conv_id)
                .eq("tenant_id", tenant_id)
                .single()
                .execute()
            )
            return result.data
        except Exception as e:
            if "PGRST116" in str(e) or "No rows" in str(e):
                return None
            logger.error(f"get_by_id conversation {conv_id} failed: {e}")
            raise ServiceException(f"Failed to fetch conversation: {e}")

    async def create(self, data: dict) -> dict:
        try:
            result = self.db.table("conversations").insert(data).execute()
            if not result.data:
                raise ServiceException("Conversation creation returned no data")
            return result.data[0] if isinstance(result.data, list) else result.data
        except ServiceException:
            raise
        except Exception as e:
            logger.error(f"create conversation failed: {e}")
            raise ServiceException(f"Failed to create conversation: {e}")

    async def update(self, conv_id: str, tenant_id: str, data: dict) -> dict:
        try:
            result = (
                self.db.table("conversations")
                .update(data)
                .eq("id", conv_id)
                .eq("tenant_id", tenant_id)
                .execute()
            )
            if not result.data:
                raise NotFoundException("Conversation", conv_id)
            return result.data[0] if isinstance(result.data, list) else result.data
        except (NotFoundException, ServiceException):
            raise
        except Exception as e:
            logger.error(f"update conversation {conv_id} failed: {e}")
            raise ServiceException(f"Failed to update conversation: {e}")

    async def count_active(self, tenant_id: str) -> int:
        try:
            result = (
                self.db.table("conversations")
                .select("id", count="exact")
                .eq("tenant_id", tenant_id)
                .eq("status", "active")
                .execute()
            )
            return result.count or 0
        except Exception as e:
            logger.error(f"count_active conversations failed: {e}")
            return 0
