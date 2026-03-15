from __future__ import annotations

import logging

from app.integrations.openai_client import chat_completion, generate_embedding
from app.repositories.knowledge_repo import KnowledgeChunkRepository

logger = logging.getLogger(__name__)


class RAGService:
    def __init__(self, chunk_repo: KnowledgeChunkRepository, openai=None):
        self.chunk_repo = chunk_repo

    async def retrieve_context(
        self,
        query: str,
        tenant_id: str,
        top_k: int = 5,
        collection_id: str = None,
    ) -> list[dict]:
        """Embed query -> pgvector search -> return top-K chunks with metadata."""
        embedding = await generate_embedding(query)
        chunks = await self.chunk_repo.vector_search(embedding, tenant_id, top_k, collection_id)
        return chunks

    async def generate_answer(
        self,
        query: str,
        context_chunks: list[dict],
        history: list[dict],
        system_prompt: str = None,
        model: str = None,
        temperature: float = None,
    ) -> tuple[str, list[dict]]:
        """Build prompt with context + history -> LLM -> return (answer, citations)."""
        context_text = "\n\n".join(
            [f"[{i + 1}] {c['content']}" for i, c in enumerate(context_chunks)]
        )
        if context_text:
            system = system_prompt or (
                f"You are Euron, an AI customer support assistant.\n"
                f"Answer based on the provided knowledge base context. "
                f"If the answer is not in the context, say so honestly.\n"
                f"Always be professional, concise, and helpful.\n\n"
                f"Context:\n{context_text}"
            )
        else:
            system = system_prompt or (
                "You are Euron, an AI customer support assistant. "
                "Be helpful, professional, and concise."
            )

        messages = (
            [{"role": "system", "content": system}]
            + history
            + [{"role": "user", "content": query}]
        )
        answer = await chat_completion(messages, model=model, temperature=temperature)
        citations = [
            {
                "document_id": c.get("document_id", ""),
                "title": c.get("document_title", ""),
                "chunk": c["content"][:200],
                "score": c.get("score", 0.0),
            }
            for c in context_chunks
        ]
        return answer, citations
