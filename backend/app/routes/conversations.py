from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.core.security import get_current_user
from app.integrations.supabase_client import get_supabase
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.message_repo import MessageRepository
from app.schemas.chat import ConversationResponse
from app.services.conversation_service import ConversationService

router = APIRouter()
logger = logging.getLogger(__name__)


def get_conversation_service() -> ConversationService:
    db = get_supabase()
    return ConversationService(
        conversation_repo=ConversationRepository(db),
        message_repo=MessageRepository(db),
    )


@router.get("/", response_model=list[ConversationResponse])
async def list_conversations(
    status: Optional[str] = Query(default=None),
    customer_id: Optional[str] = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: dict = Depends(get_current_user),
    service: ConversationService = Depends(get_conversation_service),
):
    return await service.list(
        tenant_id=user["tenant_id"],
        status=status,
        customer_id=customer_id,
        limit=limit,
        offset=offset,
    )


@router.get("/{conv_id}", response_model=ConversationResponse)
async def get_conversation(
    conv_id: str,
    user: dict = Depends(get_current_user),
    service: ConversationService = Depends(get_conversation_service),
):
    return await service.get(conv_id=conv_id, tenant_id=user["tenant_id"])


@router.post("/", response_model=ConversationResponse, status_code=201)
async def create_conversation(
    channel: str = "web",
    user: dict = Depends(get_current_user),
    service: ConversationService = Depends(get_conversation_service),
):
    return await service.create(
        customer_id=user["user_id"],
        tenant_id=user["tenant_id"],
        channel=channel,
    )


@router.patch("/{conv_id}", response_model=ConversationResponse)
async def update_conversation(
    conv_id: str,
    data: dict,
    user: dict = Depends(get_current_user),
    service: ConversationService = Depends(get_conversation_service),
):
    return await service.update(
        conv_id=conv_id,
        tenant_id=user["tenant_id"],
        data=data,
    )


@router.get("/{conv_id}/messages")
async def get_conversation_messages(
    conv_id: str,
    user: dict = Depends(get_current_user),
    service: ConversationService = Depends(get_conversation_service),
):
    messages = await service.get_messages(conv_id=conv_id, tenant_id=user["tenant_id"])
    return {"data": messages, "conversation_id": conv_id}
