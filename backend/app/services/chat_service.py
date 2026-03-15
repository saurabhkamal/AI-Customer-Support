from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.core.exceptions import NotFoundException
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.message_repo import MessageRepository
from app.services.rag_service import RAGService

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(
        self,
        conversation_repo: ConversationRepository,
        message_repo: MessageRepository,
        rag_service: RAGService,
    ):
        self.conversation_repo = conversation_repo
        self.message_repo = message_repo
        self.rag_service = rag_service

    async def handle_message(
        self,
        conversation_id: str,
        content: str,
        tenant_id: str,
        user_id: str,
    ) -> dict:
        """
        1. Store user message
        2. Retrieve RAG context
        3. Get conversation history (last 10)
        4. Generate AI answer
        5. Store AI response with citations
        6. Return response message dict
        """
        now = datetime.now(timezone.utc).isoformat()

        # Verify conversation exists
        conversation = await self.conversation_repo.get_by_id(conversation_id, tenant_id)
        if not conversation:
            raise NotFoundException("Conversation", conversation_id)

        # Step 1: store user message
        user_msg = await self.message_repo.create(
            {
                "conversation_id": conversation_id,
                "role": "user",
                "content": content,
                "metadata": {"user_id": user_id},
                "created_at": now,
            }
        )

        # Step 3: get history (last 10 messages before the one we just added)
        all_messages = await self.message_repo.list_by_conversation(
            conversation_id, limit=11, offset=0
        )
        # Build history excluding the message we just inserted (it's last)
        history_messages = all_messages[:-1] if len(all_messages) > 1 else []
        history = [
            {"role": m["role"], "content": m["content"]}
            for m in history_messages[-10:]
        ]

        # Step 2: retrieve RAG context
        context_chunks = await self.rag_service.retrieve_context(
            content, tenant_id, top_k=5
        )

        # Step 4: generate AI answer
        answer, citations = await self.rag_service.generate_answer(
            query=content,
            context_chunks=context_chunks,
            history=history,
        )

        # Step 5: store AI response
        ai_now = datetime.now(timezone.utc).isoformat()
        ai_msg = await self.message_repo.create(
            {
                "conversation_id": conversation_id,
                "role": "assistant",
                "content": answer,
                "metadata": {"citations": citations},
                "created_at": ai_now,
            }
        )

        # Build response message dict
        return {
            "id": ai_msg.get("id", ""),
            "conversation_id": conversation_id,
            "role": "assistant",
            "content": answer,
            "citations": citations,
            "created_at": ai_msg.get("created_at", ai_now),
        }

    async def get_history(
        self,
        conversation_id: str,
        tenant_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        # Verify conversation exists and belongs to tenant
        conversation = await self.conversation_repo.get_by_id(conversation_id, tenant_id)
        if not conversation:
            raise NotFoundException("Conversation", conversation_id)
        return await self.message_repo.list_by_conversation(conversation_id, limit, offset)

    async def get_or_create_conversation(self, customer_id: str, tenant_id: str) -> dict:
        """Return active conversation or create a new one."""
        existing = await self.conversation_repo.list(
            tenant_id=tenant_id,
            status="active",
            customer_id=customer_id,
            limit=1,
        )
        if existing:
            return existing[0]
        return await self.conversation_repo.create(
            {
                "customer_id": customer_id,
                "tenant_id": tenant_id,
                "status": "active",
                "channel": "web",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
        )
