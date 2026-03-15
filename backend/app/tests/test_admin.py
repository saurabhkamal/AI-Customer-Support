import pytest
from unittest.mock import MagicMock


def _make_agent(agent_id: str = "agent-1", tenant_id: str = "tenant-123") -> dict:
    return {
        "id": agent_id,
        "user_id": "user-agent-1",
        "email": "agent@example.com",
        "name": "Agent One",
        "status": "available",
        "active_tickets": 2,
        "skills": ["billing", "tech"],
        "tenant_id": tenant_id,
        "created_at": "2024-01-01T00:00:00+00:00",
        "users": {"email": "agent@example.com", "name": "Agent One"},
    }


def _setup_agents(mock_supabase, agents: list[dict], single_agent: dict | None = None):
    list_result = MagicMock()
    list_result.data = agents

    single_result = MagicMock()
    single_result.data = single_agent or (agents[0] if agents else None)

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.execute.return_value = list_result

    single_query = MagicMock()
    single_query.execute.return_value = single_result
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query
    return mock_query


# ---------------------------------------------------------------------------
# GET /admin/agents
# ---------------------------------------------------------------------------

def test_list_agents_admin_success(client, mock_supabase, auth_headers_admin):
    agents = [_make_agent()]
    _setup_agents(mock_supabase, agents)

    r = client.get("/api/v1/admin/agents", headers=auth_headers_admin)
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_list_agents_agent_rejected(client, auth_headers_agent):
    r = client.get("/api/v1/admin/agents", headers=auth_headers_agent)
    assert r.status_code == 403


def test_list_agents_customer_rejected(client, auth_headers_customer):
    r = client.get("/api/v1/admin/agents", headers=auth_headers_customer)
    assert r.status_code == 403


# ---------------------------------------------------------------------------
# PATCH /admin/agents/{id}
# ---------------------------------------------------------------------------

def test_update_agent_admin_success(client, mock_supabase, auth_headers_admin):
    agent = _make_agent()
    updated_agent = {**agent, "status": "busy"}
    _setup_agents(mock_supabase, [updated_agent], single_agent=updated_agent)

    r = client.patch(
        "/api/v1/admin/agents/agent-1",
        headers=auth_headers_admin,
        json={"status": "busy"},
    )
    assert r.status_code == 200


def test_update_agent_agent_rejected(client, auth_headers_agent):
    r = client.patch(
        "/api/v1/admin/agents/agent-1",
        headers=auth_headers_agent,
        json={"status": "busy"},
    )
    assert r.status_code == 403


# ---------------------------------------------------------------------------
# GET /admin/config/ai
# ---------------------------------------------------------------------------

def test_get_ai_config_admin_success(client, auth_headers_admin):
    r = client.get("/api/v1/admin/config/ai", headers=auth_headers_admin)
    assert r.status_code == 200
    body = r.json()
    assert "model" in body
    assert "temperature" in body
    assert "max_tokens" in body
    assert "system_prompt" in body
    assert "rag_top_k" in body


def test_get_ai_config_agent_rejected(client, auth_headers_agent):
    r = client.get("/api/v1/admin/config/ai", headers=auth_headers_agent)
    assert r.status_code == 403


def test_get_ai_config_returns_ai_config_response_fields(client, auth_headers_admin):
    r = client.get("/api/v1/admin/config/ai", headers=auth_headers_admin)
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body["model"], str)
    assert isinstance(body["temperature"], float)
    assert isinstance(body["max_tokens"], int)
    assert isinstance(body["system_prompt"], str)
    assert isinstance(body["rag_top_k"], int)


# ---------------------------------------------------------------------------
# PATCH /admin/config/ai
# ---------------------------------------------------------------------------

def test_update_ai_config_admin_success(client, auth_headers_admin):
    r = client.patch(
        "/api/v1/admin/config/ai",
        headers=auth_headers_admin,
        json={"temperature": 0.5},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["temperature"] == 0.5


def test_update_ai_config_agent_rejected(client, auth_headers_agent):
    r = client.patch(
        "/api/v1/admin/config/ai",
        headers=auth_headers_agent,
        json={"temperature": 0.5},
    )
    assert r.status_code == 403


def test_update_ai_config_partial_update_works(client, auth_headers_admin):
    # First get the current config
    r_get = client.get("/api/v1/admin/config/ai", headers=auth_headers_admin)
    original = r_get.json()

    # Partial update: only change system_prompt
    new_prompt = "You are a specialized billing support agent."
    r = client.patch(
        "/api/v1/admin/config/ai",
        headers=auth_headers_admin,
        json={"system_prompt": new_prompt},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["system_prompt"] == new_prompt
    # Other fields should remain (at least model should still be a non-empty string)
    assert isinstance(body["model"], str)
    assert len(body["model"]) > 0
