from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

from app.core.security import create_access_token


def _customer_headers() -> dict:
    token = create_access_token(
        {"sub": "customer-123", "role": "customer", "tenant_id": "tenant-123"}
    )
    return {"Authorization": f"Bearer {token}"}


def _make_conversation() -> dict:
    return {
        "id": "conv-1",
        "customer_id": "customer-123",
        "status": "active",
        "channel": "web",
        "created_at": "2024-01-01T00:00:00+00:00",
        "updated_at": "2024-01-01T00:00:00+00:00",
        "tenant_id": "tenant-123",
    }


def _make_ai_message() -> dict:
    return {
        "id": "msg-ai-1",
        "conversation_id": "conv-1",
        "role": "assistant",
        "content": "AI response",
        "metadata": {"citations": []},
        "created_at": "2024-01-01T00:00:00+00:00",
    }


def _make_mock_db(conversation: dict, ai_msg: dict):
    """Build a configured mock DB for the chat flow."""
    conv_result = MagicMock()
    conv_result.data = conversation

    ai_result = MagicMock()
    ai_result.data = [ai_msg]

    empty_result = MagicMock()
    empty_result.data = []

    call_count = {"n": 0}

    def execute_side_effect():
        call_count["n"] += 1
        n = call_count["n"]
        # Calls: 1=insert user msg, 2=list history, 3=insert AI msg
        if n in (1, 3):
            return ai_result
        return empty_result

    mock_query = MagicMock()
    for attr in ["select", "insert", "eq", "order", "limit", "offset"]:
        getattr(mock_query, attr).return_value = mock_query
    mock_query.execute.side_effect = execute_side_effect

    single_query = MagicMock()
    single_query.execute.return_value = conv_result
    mock_query.single.return_value = single_query

    mock_db = MagicMock()
    mock_db.table.return_value = mock_query
    mock_db.rpc.return_value = MagicMock(execute=MagicMock(return_value=empty_result))

    return mock_db


# ---------------------------------------------------------------------------
# POST /chat/completions
# ---------------------------------------------------------------------------

def test_chat_completion_success(client):
    conversation = _make_conversation()
    ai_msg = _make_ai_message()
    mock_db = _make_mock_db(conversation, ai_msg)

    mock_embed = AsyncMock(return_value=[0.1] * 1536)
    mock_chat_fn = AsyncMock(return_value="AI response")

    with patch("app.routes.chat.get_supabase", return_value=mock_db), \
         patch("app.services.rag_service.generate_embedding", mock_embed), \
         patch("app.services.rag_service.chat_completion", mock_chat_fn):

        r = client.post(
            "/api/v1/chat/completions",
            headers=_customer_headers(),
            json={"conversation_id": "conv-1", "content": "Hello, I need help"},
        )
    assert r.status_code == 200


def test_chat_completion_returns_ai_response_with_citations(client):
    conversation = _make_conversation()
    ai_msg = _make_ai_message()
    ai_msg["content"] = "Here is how I can help you."
    mock_db = _make_mock_db(conversation, ai_msg)

    mock_embed = AsyncMock(return_value=[0.1] * 1536)
    mock_chat_fn = AsyncMock(return_value="Here is how I can help you.")

    with patch("app.routes.chat.get_supabase", return_value=mock_db), \
         patch("app.services.rag_service.generate_embedding", mock_embed), \
         patch("app.services.rag_service.chat_completion", mock_chat_fn):

        r = client.post(
            "/api/v1/chat/completions",
            headers=_customer_headers(),
            json={"conversation_id": "conv-1", "content": "What is your refund policy?"},
        )
    assert r.status_code == 200
    body = r.json()
    assert "content" in body
    assert "citations" in body
    assert isinstance(body["citations"], list)


# ---------------------------------------------------------------------------
# GET /chat/conversations/{id}/history
# ---------------------------------------------------------------------------

def test_get_history_success(client, mock_supabase, auth_headers_customer):
    conversation = _make_conversation()
    messages = [
        {
            "id": "m1",
            "conversation_id": "conv-1",
            "role": "user",
            "content": "Hello",
            "created_at": "2024-01-01",
        },
        {
            "id": "m2",
            "conversation_id": "conv-1",
            "role": "assistant",
            "content": "Hi there",
            "created_at": "2024-01-01",
        },
    ]

    conv_result = MagicMock()
    conv_result.data = conversation

    hist_result = MagicMock()
    hist_result.data = messages

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.execute.return_value = hist_result

    single_query = MagicMock()
    single_query.execute.return_value = conv_result
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query

    r = client.get(
        "/api/v1/chat/conversations/conv-1/history",
        headers=auth_headers_customer,
    )
    assert r.status_code == 200
    body = r.json()
    assert "data" in body


def test_get_history_pagination(client, mock_supabase, auth_headers_customer):
    conversation = _make_conversation()
    messages = [
        {
            "id": f"m{i}",
            "conversation_id": "conv-1",
            "role": "user",
            "content": f"msg {i}",
            "created_at": "2024-01-01",
        }
        for i in range(5)
    ]

    conv_result = MagicMock()
    conv_result.data = conversation

    hist_result = MagicMock()
    hist_result.data = messages

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.execute.return_value = hist_result

    single_query = MagicMock()
    single_query.execute.return_value = conv_result
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query

    r = client.get(
        "/api/v1/chat/conversations/conv-1/history?limit=10&offset=0",
        headers=auth_headers_customer,
    )
    assert r.status_code == 200
    assert "data" in r.json()
