from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.core.exceptions import NotFoundException
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.message_repo import MessageRepository

logger = logging.getLogger(__name__)


class ConversationService:
    def __init__(
        self,
        conversation_repo: ConversationRepository,
        message_repo: MessageRepository,
    ):
        self.conversation_repo = conversation_repo
        self.message_repo = message_repo

    async def list(
        self,
        tenant_id: str,
        status: str = None,
        customer_id: str = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[dict]:
        return await self.conversation_repo.list(tenant_id, status, customer_id, limit, offset)

    async def get(self, conv_id: str, tenant_id: str) -> dict:
        conversation = await self.conversation_repo.get_by_id(conv_id, tenant_id)
        if not conversation:
            raise NotFoundException("Conversation", conv_id)
        return conversation

    async def create(
        self,
        customer_id: str,
        tenant_id: str,
        channel: str = "web",
    ) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        return await self.conversation_repo.create(
            {
                "customer_id": customer_id,
                "tenant_id": tenant_id,
                "status": "active",
                "channel": channel,
                "created_at": now,
                "updated_at": now,
            }
        )

    async def update(self, conv_id: str, tenant_id: str, data: dict) -> dict:
        conversation = await self.conversation_repo.get_by_id(conv_id, tenant_id)
        if not conversation:
            raise NotFoundException("Conversation", conv_id)
        update_data = {k: v for k, v in data.items() if v is not None}
        update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
        return await self.conversation_repo.update(conv_id, tenant_id, update_data)

    async def get_messages(self, conv_id: str, tenant_id: str) -> list[dict]:
        conversation = await self.conversation_repo.get_by_id(conv_id, tenant_id)
        if not conversation:
            raise NotFoundException("Conversation", conv_id)
        return await self.message_repo.list_by_conversation(conv_id)
