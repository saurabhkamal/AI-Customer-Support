from __future__ import annotations

import io
import logging
from datetime import datetime, timezone

import httpx
from pypdf import PdfReader

from app.integrations.openai_client import generate_embedding
from app.integrations.supabase_client import get_supabase

logger = logging.getLogger(__name__)


def parse_pdf(content: bytes) -> str:
    """Extract text from PDF bytes."""
    reader = PdfReader(io.BytesIO(content))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into overlapping chunks by word count."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        start += chunk_size - overlap
    return [c for c in chunks if c.strip()]


async def ingest_document(
    doc_id: str,
    tenant_id: str,
    content: bytes,
    source_type: str = "pdf",
) -> None:
    """
    1. Update status -> 'processing'
    2. Parse content (pdf or plain text)
    3. Chunk text
    4. For each chunk: generate_embedding
    5. Batch insert chunks into knowledge_chunks
    6. Update status -> 'ready'
    On any error: update status -> 'failed', log error
    """
    db = get_supabase()
    try:
        # Step 1: mark processing
        db.table("knowledge_documents").update(
            {"status": "processing", "updated_at": datetime.now(timezone.utc).isoformat()}
        ).eq("id", doc_id).execute()

        # Step 2: parse
        if source_type == "pdf":
            text = parse_pdf(content)
        else:
            text = content.decode("utf-8", errors="replace")

        if not text.strip():
            raise ValueError("Parsed document is empty")

        # Step 3: chunk
        from app.core.config import settings
        chunks = chunk_text(text, chunk_size=settings.chunk_size, overlap=settings.chunk_overlap)

        # Step 4 + 5: embed and batch insert
        chunk_records = []
        for i, chunk_content in enumerate(chunks):
            embedding = await generate_embedding(chunk_content)
            chunk_records.append(
                {
                    "document_id": doc_id,
                    "tenant_id": tenant_id,
                    "content": chunk_content,
                    "embedding": embedding,
                    "chunk_index": i,
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
            )

        if chunk_records:
            db.table("knowledge_chunks").insert(chunk_records).execute()

        # Step 6: mark ready
        db.table("knowledge_documents").update(
            {
                "status": "ready",
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "chunk_count": len(chunk_records),
            }
        ).eq("id", doc_id).execute()

        logger.info(
            f"Ingested document {doc_id}: {len(chunk_records)} chunks",
            extra={"doc_id": doc_id, "tenant_id": tenant_id},
        )

    except Exception as e:
        logger.error(f"Ingestion failed for document {doc_id}: {e}")
        try:
            db.table("knowledge_documents").update(
                {
                    "status": "failed",
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                }
            ).eq("id", doc_id).execute()
        except Exception as update_err:
            logger.error(f"Failed to update document status to failed: {update_err}")


async def ingest_url_content(doc_id: str, tenant_id: str, url: str) -> None:
    """Fetch URL content via httpx, extract text, then call ingest flow."""
    try:
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            content_type = response.headers.get("content-type", "")

            if "pdf" in content_type:
                content = response.content
                source_type = "pdf"
            else:
                content = response.text.encode("utf-8")
                source_type = "text"

        await ingest_document(doc_id, tenant_id, content, source_type=source_type)

    except Exception as e:
        logger.error(f"ingest_url_content failed for {url}: {e}")
        db = get_supabase()
        try:
            db.table("knowledge_documents").update(
                {
                    "status": "failed",
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                }
            ).eq("id", doc_id).execute()
        except Exception:
            pass
