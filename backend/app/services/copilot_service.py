from __future__ import annotations

import json
import logging

from app.integrations.openai_client import chat_completion
from app.repositories.ticket_repo import TicketRepository
from app.services.rag_service import RAGService

logger = logging.getLogger(__name__)


class CopilotService:
    def __init__(self, ticket_repo: TicketRepository, rag_service: RAGService):
        self.ticket_repo = ticket_repo
        self.rag_service = rag_service

    async def suggest_reply(self, ticket_id: str, tenant_id: str) -> dict:
        """
        1. Get last 10 ticket messages as conversation history
        2. rag_service.retrieve_context(last_user_message, tenant_id, top_k=3)
        3. LLM: generate professional agent reply based on history + KB context
        4. Return {suggestion, sources}
        """
        messages = await self.ticket_repo.get_messages(ticket_id, tenant_id)

        if not messages:
            return {
                "suggestion": "Thank you for contacting us. How can I assist you today?",
                "sources": [],
            }

        # Get last customer message for RAG query
        last_customer_msg = next(
            (m["content"] for m in reversed(messages) if m.get("role") == "customer"),
            messages[-1]["content"],
        )

        # Retrieve KB context
        context_chunks = await self.rag_service.retrieve_context(
            last_customer_msg, tenant_id, top_k=3
        )

        context_text = "\n\n".join(
            [f"[{i + 1}] {c['content']}" for i, c in enumerate(context_chunks)]
        )

        history_text = "\n".join(
            [f"{m.get('role', 'unknown').upper()}: {m['content']}" for m in messages[-10:]]
        )

        system = (
            "You are a professional customer support agent. "
            "Generate a helpful, empathetic, and concise reply to the customer's issue. "
            "Use the conversation history and knowledge base context provided.\n\n"
        )
        if context_text:
            system += f"Knowledge Base Context:\n{context_text}\n\n"

        prompt_messages = [
            {"role": "system", "content": system},
            {
                "role": "user",
                "content": (
                    f"Conversation history:\n{history_text}\n\n"
                    "Generate a professional agent reply to address the customer's most recent concern:"
                ),
            },
        ]

        suggestion = await chat_completion(prompt_messages)
        sources = [
            {
                "document_id": c.get("document_id", ""),
                "title": c.get("document_title", ""),
                "chunk": c["content"][:200],
                "score": c.get("score", 0.0),
            }
            for c in context_chunks
        ]

        return {"suggestion": suggestion, "sources": sources}

    async def summarize(self, ticket_id: str, tenant_id: str) -> dict:
        """
        1. Get all ticket messages
        2. LLM: generate summary + key_points
        3. Return {summary, key_points}
        """
        messages = await self.ticket_repo.get_messages(ticket_id, tenant_id)

        if not messages:
            return {"summary": "No messages in this ticket yet.", "key_points": []}

        conversation_text = "\n".join(
            [f"{m.get('role', 'unknown').upper()}: {m['content']}" for m in messages]
        )

        prompt_messages = [
            {
                "role": "system",
                "content": (
                    "You are a customer support analyst. "
                    "Summarize the support ticket conversation and extract key points. "
                    "Respond with valid JSON in this exact format: "
                    '{"summary": "...", "key_points": ["point1", "point2", ...]}'
                ),
            },
            {
                "role": "user",
                "content": f"Ticket conversation:\n{conversation_text}\n\nProvide summary and key points as JSON:",
            },
        ]

        response = await chat_completion(prompt_messages)

        try:
            # Strip markdown code blocks if present
            cleaned = response.strip()
            if cleaned.startswith("```"):
                lines = cleaned.split("\n")
                cleaned = "\n".join(lines[1:-1])
            parsed = json.loads(cleaned)
            return {
                "summary": parsed.get("summary", response),
                "key_points": parsed.get("key_points", []),
            }
        except (json.JSONDecodeError, ValueError):
            logger.warning(f"Failed to parse LLM summarize response as JSON for ticket {ticket_id}")
            return {"summary": response, "key_points": []}

    async def retrieve_kb(
        self,
        query: str,
        tenant_id: str,
        top_k: int = 3,
        collection_id: str = None,
    ) -> dict:
        """RAG retrieval only — no generation."""
        chunks = await self.rag_service.retrieve_context(
            query, tenant_id, top_k, collection_id
        )
        return {"chunks": chunks}
