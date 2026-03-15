from typing import Optional

from pydantic import BaseModel


class Citation(BaseModel):
    document_id: str
    title: str
    chunk: str
    score: float


class ChatMessageResponse(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    citations: list[Citation] = []
    created_at: str


class ChatCompletionRequest(BaseModel):
    conversation_id: str
    content: str


class ConversationResponse(BaseModel):
    id: str
    customer_id: str
    status: str
    channel: str
    created_at: str
    updated_at: str
    tenant_id: str
