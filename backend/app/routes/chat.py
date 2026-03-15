from __future__ import annotations

import json
import logging

from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect

from app.core.security import decode_token, get_current_user
from app.integrations.supabase_client import get_supabase
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.knowledge_repo import KnowledgeChunkRepository
from app.repositories.message_repo import MessageRepository
from app.schemas.chat import ChatCompletionRequest, ChatMessageResponse
from app.services.chat_service import ChatService
from app.services.rag_service import RAGService

router = APIRouter()
logger = logging.getLogger(__name__)


def get_chat_service() -> ChatService:
    db = get_supabase()
    conversation_repo = ConversationRepository(db)
    message_repo = MessageRepository(db)
    chunk_repo = KnowledgeChunkRepository(db)
    rag_service = RAGService(chunk_repo=chunk_repo)
    return ChatService(
        conversation_repo=conversation_repo,
        message_repo=message_repo,
        rag_service=rag_service,
    )


@router.post("/completions", response_model=ChatMessageResponse)
async def chat_completion(
    body: ChatCompletionRequest,
    user: dict = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
):
    result = await chat_service.handle_message(
        conversation_id=body.conversation_id,
        content=body.content,
        tenant_id=user["tenant_id"],
        user_id=user["user_id"],
    )
    return ChatMessageResponse(**result)


@router.get("/conversations/{conversation_id}/history")
async def get_history(
    conversation_id: str,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user: dict = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
):
    messages = await chat_service.get_history(
        conversation_id=conversation_id,
        tenant_id=user["tenant_id"],
        limit=limit,
        offset=offset,
    )
    return {"data": messages, "conversation_id": conversation_id}


@router.websocket("/ws/chat/{conversation_id}")
async def websocket_chat(
    websocket: WebSocket,
    conversation_id: str,
    token: str = Query(...),
):
    """
    1. Decode token from query param
    2. Accept WebSocket
    3. Loop: receive JSON {content}, call chat_service.handle_message, send response JSON
    4. Handle WebSocketDisconnect
    """
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            await websocket.close(code=4001, reason="Invalid token type")
            return
        user_id = payload.get("sub")
        tenant_id = payload.get("tenant_id")
        if not user_id or not tenant_id:
            await websocket.close(code=4001, reason="Token missing required fields")
            return
    except Exception:
        await websocket.close(code=4001, reason="Invalid token")
        return

    await websocket.accept()

    db = get_supabase()
    conversation_repo = ConversationRepository(db)
    message_repo = MessageRepository(db)
    chunk_repo = KnowledgeChunkRepository(db)
    rag_service = RAGService(chunk_repo=chunk_repo)
    chat_service = ChatService(
        conversation_repo=conversation_repo,
        message_repo=message_repo,
        rag_service=rag_service,
    )

    try:
        while True:
            data = await websocket.receive_text()
            try:
                payload_data = json.loads(data)
                content = payload_data.get("content", "")
                if not content:
                    await websocket.send_json({"error": "content is required"})
                    continue

                result = await chat_service.handle_message(
                    conversation_id=conversation_id,
                    content=content,
                    tenant_id=tenant_id,
                    user_id=user_id,
                )
                await websocket.send_json(result)
            except Exception as e:
                logger.error(f"WebSocket message handling error: {e}")
                await websocket.send_json({"error": str(e)})
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for conversation {conversation_id}")
