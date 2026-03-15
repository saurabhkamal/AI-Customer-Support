from typing import Optional

from pydantic import BaseModel


class SuggestReplyRequest(BaseModel):
    ticket_id: str
    conversation_id: Optional[str] = None


class SuggestReplyResponse(BaseModel):
    suggestion: str
    sources: list[dict] = []


class SummarizeRequest(BaseModel):
    ticket_id: str


class SummarizeResponse(BaseModel):
    summary: str
    key_points: list[str] = []


class KBRetrieveRequest(BaseModel):
    query: str
    top_k: int = 3
    collection_id: Optional[str] = None


class KBRetrieveResponse(BaseModel):
    chunks: list[dict]
