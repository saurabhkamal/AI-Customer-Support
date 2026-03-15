import io
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


def _make_document(doc_id: str = "doc-1", tenant_id: str = "tenant-123") -> dict:
    return {
        "id": doc_id,
        "title": "Test Document",
        "source_type": "pdf",
        "source_url": None,
        "status": "ready",
        "collection_id": None,
        "created_at": "2024-01-01T00:00:00+00:00",
        "updated_at": "2024-01-01T00:00:00+00:00",
        "tenant_id": tenant_id,
    }


def _make_collection(col_id: str = "col-1", tenant_id: str = "tenant-123") -> dict:
    return {
        "id": col_id,
        "name": "Test Collection",
        "description": "A test collection",
        "document_count": 0,
        "tenant_id": tenant_id,
        "created_at": "2024-01-01T00:00:00+00:00",
    }


def _setup_list(mock_supabase, data: list[dict]):
    result = MagicMock()
    result.data = data

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.delete.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.is_.return_value = mock_query
    mock_query.execute.return_value = result

    single_result = MagicMock()
    single_result.data = data[0] if data else None
    single_query = MagicMock()
    single_query.execute.return_value = single_result
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query
    return mock_query


# ---------------------------------------------------------------------------
# GET /knowledge/documents
# ---------------------------------------------------------------------------

def test_list_documents_success(client, mock_supabase, auth_headers_admin):
    docs = [_make_document()]
    _setup_list(mock_supabase, docs)

    r = client.get("/api/v1/knowledge/documents", headers=auth_headers_admin)
    assert r.status_code == 200
    assert isinstance(r.json(), list)


# ---------------------------------------------------------------------------
# POST /knowledge/documents (upload)
# ---------------------------------------------------------------------------

def test_upload_document_admin_success(client, mock_supabase, auth_headers_admin, mock_openai):
    doc = _make_document()
    result = MagicMock()
    result.data = [doc]

    single_result = MagicMock()
    single_result.data = doc

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.is_.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.execute.return_value = result

    single_query = MagicMock()
    single_query.execute.return_value = single_result
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query

    # Minimal PDF content (not a real PDF, but enough for the test with mocked embedding)
    with patch("app.workers.ingestion_worker.parse_pdf", return_value="Sample document content"):
        r = client.post(
            "/api/v1/knowledge/documents",
            headers=auth_headers_admin,
            data={"title": "Test Doc"},
            files={"file": ("test.pdf", b"fake pdf content", "application/pdf")},
        )
    assert r.status_code == 201


def test_upload_document_customer_rejected(client, auth_headers_customer):
    r = client.post(
        "/api/v1/knowledge/documents",
        headers=auth_headers_customer,
        data={"title": "Test Doc"},
        files={"file": ("test.pdf", b"content", "application/pdf")},
    )
    assert r.status_code == 403


# ---------------------------------------------------------------------------
# DELETE /knowledge/documents/{id}
# ---------------------------------------------------------------------------

def test_delete_document_admin_success(client, mock_supabase, auth_headers_admin):
    doc = _make_document()

    get_result = MagicMock()
    get_result.data = doc

    delete_result = MagicMock()
    delete_result.data = [doc]

    call_count = {"n": 0}

    def execute_side_effect():
        call_count["n"] += 1
        if call_count["n"] <= 2:
            return delete_result
        return delete_result

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.delete.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.is_.return_value = mock_query
    mock_query.execute.side_effect = execute_side_effect

    single_query = MagicMock()
    single_query.execute.return_value = get_result
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query

    r = client.delete("/api/v1/knowledge/documents/doc-1", headers=auth_headers_admin)
    assert r.status_code == 204


def test_delete_document_agent_rejected(client, auth_headers_agent):
    r = client.delete("/api/v1/knowledge/documents/doc-1", headers=auth_headers_agent)
    assert r.status_code == 403


# ---------------------------------------------------------------------------
# POST /knowledge/ingest-url
# ---------------------------------------------------------------------------

def test_ingest_url_success(client, mock_supabase, auth_headers_admin, mock_openai):
    doc = _make_document()
    doc["source_type"] = "url"
    doc["source_url"] = "https://example.com/help"

    result = MagicMock()
    result.data = [doc]

    single_result = MagicMock()
    single_result.data = doc

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.is_.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.execute.return_value = result

    single_query = MagicMock()
    single_query.execute.return_value = single_result
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query

    with patch(
        "app.workers.ingestion_worker.ingest_url_content", new_callable=AsyncMock
    ) as mock_ingest:
        r = client.post(
            "/api/v1/knowledge/ingest-url",
            headers=auth_headers_admin,
            json={"url": "https://example.com/help", "title": "Help Page"},
        )
    assert r.status_code == 201


# ---------------------------------------------------------------------------
# GET /knowledge/collections
# ---------------------------------------------------------------------------

def test_list_collections_success(client, mock_supabase, auth_headers_admin):
    collections = [_make_collection()]
    _setup_list(mock_supabase, collections)

    r = client.get("/api/v1/knowledge/collections", headers=auth_headers_admin)
    assert r.status_code == 200
    assert isinstance(r.json(), list)


# ---------------------------------------------------------------------------
# POST /knowledge/collections
# ---------------------------------------------------------------------------

def test_create_collection_admin_success(client, mock_supabase, auth_headers_admin):
    col = _make_collection()
    result = MagicMock()
    result.data = [col]

    mock_query = MagicMock()
    mock_query.insert.return_value = mock_query
    mock_query.execute.return_value = result

    mock_supabase.table.return_value = mock_query

    r = client.post(
        "/api/v1/knowledge/collections",
        headers=auth_headers_admin,
        json={"name": "Test Collection", "description": "A test collection"},
    )
    assert r.status_code == 201


def test_create_collection_agent_rejected(client, auth_headers_agent):
    r = client.post(
        "/api/v1/knowledge/collections",
        headers=auth_headers_agent,
        json={"name": "Test Collection"},
    )
    assert r.status_code == 403
