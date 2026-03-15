from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

from app.core.security import create_access_token


def _agent_headers() -> dict:
    token = create_access_token(
        {"sub": "agent-123", "role": "agent", "tenant_id": "tenant-123"}
    )
    return {"Authorization": f"Bearer {token}"}


def _make_ticket() -> dict:
    return {
        "id": "ticket-1",
        "subject": "Test Issue",
        "status": "open",
        "priority": "medium",
        "customer_id": "user-123",
        "assigned_agent_id": None,
        "tenant_id": "tenant-123",
        "created_at": "2024-01-01T00:00:00+00:00",
        "updated_at": "2024-01-01T00:00:00+00:00",
        "closed_at": None,
        "conversation_id": None,
    }


def _make_ticket_message(role: str = "customer", content: str = "I need help") -> dict:
    return {
        "id": "msg-1",
        "ticket_id": "ticket-1",
        "role": role,
        "content": content,
        "created_at": "2024-01-01T00:00:00+00:00",
    }


def _make_mock_db_for_copilot(messages: list[dict]):
    """Build a mock DB for copilot tests."""
    ticket = _make_ticket()
    ticket_result = MagicMock()
    ticket_result.data = ticket

    msg_result = MagicMock()
    msg_result.data = messages

    rag_empty = MagicMock()
    rag_empty.data = []

    mock_query = MagicMock()
    for attr in ["select", "eq", "order", "is_"]:
        getattr(mock_query, attr).return_value = mock_query
    mock_query.execute.return_value = msg_result

    single_query = MagicMock()
    single_query.execute.return_value = ticket_result
    mock_query.single.return_value = single_query

    mock_db = MagicMock()
    mock_db.table.return_value = mock_query
    mock_db.rpc.return_value = MagicMock(execute=MagicMock(return_value=rag_empty))

    return mock_db


# ---------------------------------------------------------------------------
# POST /copilot/suggest-reply
# ---------------------------------------------------------------------------

def test_suggest_reply_success(client):
    messages = [_make_ticket_message("customer", "My order is late")]
    mock_db = _make_mock_db_for_copilot(messages)

    mock_embed = AsyncMock(return_value=[0.1] * 1536)
    mock_chat_fn = AsyncMock(return_value="We apologize for the delay.")

    with patch("app.routes.copilot.get_supabase", return_value=mock_db), \
         patch("app.services.rag_service.generate_embedding", mock_embed), \
         patch("app.services.rag_service.chat_completion", mock_chat_fn), \
         patch("app.services.copilot_service.chat_completion", mock_chat_fn):

        r = client.post(
            "/api/v1/copilot/suggest-reply",
            headers=_agent_headers(),
            json={"ticket_id": "ticket-1"},
        )
    assert r.status_code == 200


def test_suggest_reply_returns_suggestion_string(client):
    messages = [_make_ticket_message("customer", "Product broken")]
    mock_db = _make_mock_db_for_copilot(messages)

    mock_embed = AsyncMock(return_value=[0.1] * 1536)
    mock_chat_fn = AsyncMock(return_value="We are sorry to hear that. Please send us photos.")

    with patch("app.routes.copilot.get_supabase", return_value=mock_db), \
         patch("app.services.rag_service.generate_embedding", mock_embed), \
         patch("app.services.rag_service.chat_completion", mock_chat_fn), \
         patch("app.services.copilot_service.chat_completion", mock_chat_fn):

        r = client.post(
            "/api/v1/copilot/suggest-reply",
            headers=_agent_headers(),
            json={"ticket_id": "ticket-1"},
        )
    assert r.status_code == 200
    body = r.json()
    assert "suggestion" in body
    assert isinstance(body["suggestion"], str)
    assert len(body["suggestion"]) > 0
    assert "sources" in body


# ---------------------------------------------------------------------------
# POST /copilot/summarize
# ---------------------------------------------------------------------------

def test_summarize_success(client):
    messages = [
        _make_ticket_message("customer", "My account is locked"),
        _make_ticket_message("agent", "I will reset your password"),
    ]
    mock_db = _make_mock_db_for_copilot(messages)

    mock_embed = AsyncMock(return_value=[0.1] * 1536)
    mock_chat_fn = AsyncMock(
        return_value='{"summary": "Account locked, agent reset password.", "key_points": ["Account locked", "Password reset"]}'
    )

    with patch("app.routes.copilot.get_supabase", return_value=mock_db), \
         patch("app.services.rag_service.generate_embedding", mock_embed), \
         patch("app.services.copilot_service.chat_completion", mock_chat_fn):

        r = client.post(
            "/api/v1/copilot/summarize",
            headers=_agent_headers(),
            json={"ticket_id": "ticket-1"},
        )
    assert r.status_code == 200


def test_summarize_returns_summary_and_key_points(client):
    messages = [_make_ticket_message("customer", "Billing issue")]
    mock_db = _make_mock_db_for_copilot(messages)

    mock_embed = AsyncMock(return_value=[0.1] * 1536)
    mock_chat_fn = AsyncMock(
        return_value='{"summary": "Customer has billing issue.", "key_points": ["Billing", "Unresolved"]}'
    )

    with patch("app.routes.copilot.get_supabase", return_value=mock_db), \
         patch("app.services.rag_service.generate_embedding", mock_embed), \
         patch("app.services.copilot_service.chat_completion", mock_chat_fn):

        r = client.post(
            "/api/v1/copilot/summarize",
            headers=_agent_headers(),
            json={"ticket_id": "ticket-1"},
        )
    assert r.status_code == 200
    body = r.json()
    assert "summary" in body
    assert "key_points" in body
    assert isinstance(body["key_points"], list)


# ---------------------------------------------------------------------------
# POST /copilot/retrieve-kb
# ---------------------------------------------------------------------------

def test_retrieve_kb_success(client):
    rag_result = MagicMock()
    rag_result.data = [
        {"content": "Refund policy: 30 days", "document_id": "doc-1", "score": 0.9}
    ]

    mock_db = MagicMock()
    mock_db.rpc.return_value = MagicMock(execute=MagicMock(return_value=rag_result))

    mock_embed = AsyncMock(return_value=[0.1] * 1536)

    with patch("app.routes.copilot.get_supabase", return_value=mock_db), \
         patch("app.services.rag_service.generate_embedding", mock_embed):

        r = client.post(
            "/api/v1/copilot/retrieve-kb",
            headers=_agent_headers(),
            json={"query": "What is your refund policy?", "top_k": 3},
        )
    assert r.status_code == 200
    body = r.json()
    assert "chunks" in body
    assert isinstance(body["chunks"], list)


def test_retrieve_kb_unauthenticated(client):
    r = client.post(
        "/api/v1/copilot/retrieve-kb",
        json={"query": "refund policy"},
    )
    assert r.status_code == 403
