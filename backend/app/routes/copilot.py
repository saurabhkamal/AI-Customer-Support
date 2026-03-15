from __future__ import annotations

import logging

from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.integrations.supabase_client import get_supabase
from app.repositories.knowledge_repo import KnowledgeChunkRepository
from app.repositories.ticket_repo import TicketRepository
from app.schemas.copilot import (
    KBRetrieveRequest,
    KBRetrieveResponse,
    SuggestReplyRequest,
    SuggestReplyResponse,
    SummarizeRequest,
    SummarizeResponse,
)
from app.services.copilot_service import CopilotService
from app.services.rag_service import RAGService

router = APIRouter()
logger = logging.getLogger(__name__)


def get_copilot_service() -> CopilotService:
    db = get_supabase()
    chunk_repo = KnowledgeChunkRepository(db)
    rag_service = RAGService(chunk_repo=chunk_repo)
    return CopilotService(
        ticket_repo=TicketRepository(db),
        rag_service=rag_service,
    )


@router.post("/suggest-reply", response_model=SuggestReplyResponse)
async def suggest_reply(
    body: SuggestReplyRequest,
    user: dict = Depends(get_current_user),
    service: CopilotService = Depends(get_copilot_service),
):
    return await service.suggest_reply(
        ticket_id=body.ticket_id,
        tenant_id=user["tenant_id"],
    )


@router.post("/summarize", response_model=SummarizeResponse)
async def summarize(
    body: SummarizeRequest,
    user: dict = Depends(get_current_user),
    service: CopilotService = Depends(get_copilot_service),
):
    return await service.summarize(
        ticket_id=body.ticket_id,
        tenant_id=user["tenant_id"],
    )


@router.post("/retrieve-kb", response_model=KBRetrieveResponse)
async def retrieve_kb(
    body: KBRetrieveRequest,
    user: dict = Depends(get_current_user),
    service: CopilotService = Depends(get_copilot_service),
):
    return await service.retrieve_kb(
        query=body.query,
        tenant_id=user["tenant_id"],
        top_k=body.top_k,
        collection_id=body.collection_id,
    )
