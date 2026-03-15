from typing import Optional

from pydantic import BaseModel


class KnowledgeDocumentResponse(BaseModel):
    id: str
    title: str
    source_type: str
    source_url: Optional[str] = None
    status: str
    collection_id: Optional[str] = None
    created_at: str
    updated_at: str
    tenant_id: str


class CollectionResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    document_count: int = 0
    tenant_id: str
    created_at: str


class CreateCollectionRequest(BaseModel):
    name: str
    description: Optional[str] = None


class IngestUrlRequest(BaseModel):
    url: str
    title: str
    collection_id: Optional[str] = None
