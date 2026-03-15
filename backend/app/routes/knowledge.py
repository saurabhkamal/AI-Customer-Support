from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, UploadFile, File, Form

from app.core.security import get_current_user, require_role
from app.integrations.supabase_client import get_supabase
from app.repositories.knowledge_repo import (
    KnowledgeChunkRepository,
    KnowledgeCollectionRepository,
    KnowledgeDocumentRepository,
)
from app.schemas.knowledge import (
    CollectionResponse,
    CreateCollectionRequest,
    IngestUrlRequest,
    KnowledgeDocumentResponse,
)
from app.services.knowledge_service import KnowledgeService

router = APIRouter()
logger = logging.getLogger(__name__)


def get_knowledge_service() -> KnowledgeService:
    db = get_supabase()
    return KnowledgeService(
        doc_repo=KnowledgeDocumentRepository(db),
        chunk_repo=KnowledgeChunkRepository(db),
        collection_repo=KnowledgeCollectionRepository(db),
    )


@router.get("/documents", response_model=list[KnowledgeDocumentResponse])
async def list_documents(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user: dict = Depends(get_current_user),
    service: KnowledgeService = Depends(get_knowledge_service),
):
    return await service.list_documents(
        tenant_id=user["tenant_id"],
        limit=limit,
        offset=offset,
    )


@router.post("/documents", response_model=KnowledgeDocumentResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    collection_id: Optional[str] = Form(default=None),
    user: dict = Depends(require_role("admin", "agent")),
    service: KnowledgeService = Depends(get_knowledge_service),
):
    content = await file.read()
    return await service.upload_document(
        title=title,
        content=content,
        filename=file.filename or "document",
        collection_id=collection_id,
        tenant_id=user["tenant_id"],
    )


@router.delete("/documents/{doc_id}", status_code=204)
async def delete_document(
    doc_id: str,
    user: dict = Depends(require_role("admin")),
    service: KnowledgeService = Depends(get_knowledge_service),
):
    await service.delete_document(doc_id=doc_id, tenant_id=user["tenant_id"])


@router.post("/ingest-url", response_model=KnowledgeDocumentResponse, status_code=201)
async def ingest_url(
    body: IngestUrlRequest,
    user: dict = Depends(require_role("admin", "agent")),
    service: KnowledgeService = Depends(get_knowledge_service),
):
    return await service.ingest_url(
        url=body.url,
        title=body.title,
        collection_id=body.collection_id,
        tenant_id=user["tenant_id"],
    )


@router.get("/collections", response_model=list[CollectionResponse])
async def list_collections(
    user: dict = Depends(get_current_user),
    service: KnowledgeService = Depends(get_knowledge_service),
):
    return await service.list_collections(tenant_id=user["tenant_id"])


@router.post("/collections", response_model=CollectionResponse, status_code=201)
async def create_collection(
    body: CreateCollectionRequest,
    user: dict = Depends(require_role("admin")),
    service: KnowledgeService = Depends(get_knowledge_service),
):
    return await service.create_collection(
        name=body.name,
        description=body.description,
        tenant_id=user["tenant_id"],
    )
