from __future__ import annotations

import logging

from app.core.exceptions import ServiceException

logger = logging.getLogger(__name__)


class MessageRepository:
    def __init__(self, db):
        self.db = db

    async def list_by_conversation(
        self,
        conv_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        try:
            result = (
                self.db.table("messages")
                .select("*")
                .eq("conversation_id", conv_id)
                .order("created_at")
                .limit(limit)
                .offset(offset)
                .execute()
            )
            return result.data or []
        except Exception as e:
            logger.error(f"list_by_conversation {conv_id} failed: {e}")
            raise ServiceException(f"Failed to fetch messages: {e}")

    async def create(self, data: dict) -> dict:
        """data: {conversation_id, role, content, metadata}"""
        try:
            result = self.db.table("messages").insert(data).execute()
            if not result.data:
                raise ServiceException("Message creation returned no data")
            return result.data[0] if isinstance(result.data, list) else result.data
        except ServiceException:
            raise
        except Exception as e:
            logger.error(f"create message failed: {e}")
            raise ServiceException(f"Failed to create message: {e}")
