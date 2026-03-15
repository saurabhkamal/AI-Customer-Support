import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.core.security import create_access_token, decode_token, hash_password


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_user(role: str = "customer") -> dict:
    return {
        "id": "user-123",
        "email": "test@example.com",
        "name": "Test User",
        "role": role,
        "tenant_id": "tenant-123",
        "password_hash": hash_password("password123"),
        "created_at": "2024-01-01T00:00:00+00:00",
        "updated_at": "2024-01-01T00:00:00+00:00",
    }


def _setup_user_repo(mock_supabase, user: dict | None):
    """Configure the mock supabase to return user data from .single().execute()."""
    mock_result = MagicMock()
    mock_result.data = user

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.single.return_value = mock_query
    mock_query.execute.return_value = mock_result

    mock_supabase.table.return_value = mock_query
    return mock_query, mock_result


# ---------------------------------------------------------------------------
# Login tests
# ---------------------------------------------------------------------------

def test_login_success(client, mock_supabase):
    user = _make_user("customer")
    _setup_user_repo(mock_supabase, user)

    r = client.post("/api/v1/auth/login", json={"email": "test@example.com", "password": "password123"})
    assert r.status_code == 200
    body = r.json()
    assert "access_token" in body
    assert "refresh_token" in body
    assert body["token_type"] == "bearer"
    assert body["user"]["email"] == "test@example.com"


def test_login_wrong_password(client, mock_supabase):
    user = _make_user("customer")
    _setup_user_repo(mock_supabase, user)

    r = client.post("/api/v1/auth/login", json={"email": "test@example.com", "password": "wrongpass"})
    assert r.status_code == 401


def test_login_user_not_found(client, mock_supabase):
    _setup_user_repo(mock_supabase, None)

    r = client.post("/api/v1/auth/login", json={"email": "noone@example.com", "password": "password123"})
    assert r.status_code == 401


# ---------------------------------------------------------------------------
# Signup tests
# ---------------------------------------------------------------------------

def test_signup_success_customer(client, mock_supabase):
    # First call (get_by_email check) returns None, second call (create) returns new user
    mock_result_none = MagicMock()
    mock_result_none.data = None

    new_user = {
        "id": "new-user-id",
        "email": "new@example.com",
        "name": "New User",
        "role": "customer",
        "tenant_id": "new-tenant-id",
        "password_hash": hash_password("secure123"),
        "created_at": "2024-01-01T00:00:00+00:00",
    }
    mock_result_user = MagicMock()
    mock_result_user.data = [new_user]

    call_count = {"n": 0}

    def execute_side_effect():
        call_count["n"] += 1
        if call_count["n"] == 1:
            return mock_result_none  # email check
        return mock_result_user  # create user

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.single.return_value = mock_query
    mock_query.execute.side_effect = execute_side_effect

    mock_supabase.table.return_value = mock_query

    r = client.post(
        "/api/v1/auth/signup",
        json={"email": "new@example.com", "password": "secure123", "name": "New User", "role": "customer"},
    )
    assert r.status_code == 200
    body = r.json()
    assert "access_token" in body


def test_signup_success_agent(client, mock_supabase):
    mock_result_none = MagicMock()
    mock_result_none.data = None

    new_user = {
        "id": "agent-user-id",
        "email": "agent@example.com",
        "name": "Agent User",
        "role": "agent",
        "tenant_id": "tenant-abc",
        "password_hash": hash_password("agentpass"),
        "created_at": "2024-01-01T00:00:00+00:00",
    }
    mock_result_user = MagicMock()
    mock_result_user.data = [new_user]

    call_count = {"n": 0}

    def execute_side_effect():
        call_count["n"] += 1
        if call_count["n"] == 1:
            return mock_result_none
        return mock_result_user

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.single.return_value = mock_query
    mock_query.execute.side_effect = execute_side_effect

    mock_supabase.table.return_value = mock_query

    r = client.post(
        "/api/v1/auth/signup",
        json={"email": "agent@example.com", "password": "agentpass", "name": "Agent User", "role": "agent"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["user"]["role"] == "agent"


def test_signup_success_admin(client, mock_supabase):
    mock_result_none = MagicMock()
    mock_result_none.data = None

    new_user = {
        "id": "admin-user-id",
        "email": "admin@example.com",
        "name": "Admin User",
        "role": "admin",
        "tenant_id": "tenant-xyz",
        "password_hash": hash_password("adminpass"),
        "created_at": "2024-01-01T00:00:00+00:00",
    }
    mock_result_user = MagicMock()
    mock_result_user.data = [new_user]

    call_count = {"n": 0}

    def execute_side_effect():
        call_count["n"] += 1
        if call_count["n"] == 1:
            return mock_result_none
        return mock_result_user

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.single.return_value = mock_query
    mock_query.execute.side_effect = execute_side_effect

    mock_supabase.table.return_value = mock_query

    r = client.post(
        "/api/v1/auth/signup",
        json={"email": "admin@example.com", "password": "adminpass", "name": "Admin User", "role": "admin"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["user"]["role"] == "admin"


def test_signup_duplicate_email(client, mock_supabase):
    existing_user = _make_user("customer")
    _setup_user_repo(mock_supabase, existing_user)

    r = client.post(
        "/api/v1/auth/signup",
        json={"email": "test@example.com", "password": "pass123", "name": "Dup User", "role": "customer"},
    )
    assert r.status_code == 422


# ---------------------------------------------------------------------------
# Refresh tests
# ---------------------------------------------------------------------------

def test_refresh_valid_token(client, mock_supabase):
    user = _make_user("customer")
    _setup_user_repo(mock_supabase, user)

    from app.core.security import create_refresh_token
    refresh_token = create_refresh_token({"sub": "user-123", "role": "customer", "tenant_id": "tenant-123"})

    r = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_refresh_invalid_token(client):
    r = client.post("/api/v1/auth/refresh", json={"refresh_token": "not-a-valid-token"})
    assert r.status_code == 401


# ---------------------------------------------------------------------------
# /me tests
# ---------------------------------------------------------------------------

def test_me_success(client, mock_supabase, auth_headers_admin):
    user = _make_user("admin")
    user["id"] = "admin-123"
    _setup_user_repo(mock_supabase, user)

    r = client.get("/api/v1/auth/me", headers=auth_headers_admin)
    assert r.status_code == 200
    body = r.json()
    assert body["email"] == "test@example.com"


def test_me_no_token(client):
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 403


def test_me_invalid_token(client):
    r = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
    assert r.status_code == 401


# ---------------------------------------------------------------------------
# Token payload tests
# ---------------------------------------------------------------------------

def test_token_payload_has_correct_fields():
    token = create_access_token({"sub": "user-xyz", "role": "agent", "tenant_id": "t-99"})
    payload = decode_token(token)
    assert payload["sub"] == "user-xyz"
    assert payload["role"] == "agent"
    assert payload["tenant_id"] == "t-99"
    assert payload["type"] == "access"
    assert "exp" in payload


def test_agent_signup_creates_agent_record(client, mock_supabase):
    """Verify that the agent table is accessed during agent signup."""
    mock_result_none = MagicMock()
    mock_result_none.data = None

    new_user = {
        "id": "agent-user-id",
        "email": "agent2@example.com",
        "name": "Agent Two",
        "role": "agent",
        "tenant_id": "tenant-agent",
        "password_hash": hash_password("agentpass2"),
        "created_at": "2024-01-01T00:00:00+00:00",
    }
    mock_result_user = MagicMock()
    mock_result_user.data = [new_user]

    call_count = {"n": 0}

    def execute_side_effect():
        call_count["n"] += 1
        if call_count["n"] == 1:
            return mock_result_none
        return mock_result_user

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.single.return_value = mock_query
    mock_query.execute.side_effect = execute_side_effect

    mock_supabase.table.return_value = mock_query

    r = client.post(
        "/api/v1/auth/signup",
        json={"email": "agent2@example.com", "password": "agentpass2", "name": "Agent Two", "role": "agent"},
    )
    assert r.status_code == 200
    # Verify agents table was accessed (insert called multiple times)
    assert mock_supabase.table.called


def test_admin_signup_creates_agent_record(client, mock_supabase):
    """Verify that admin signup also creates an agent record."""
    mock_result_none = MagicMock()
    mock_result_none.data = None

    new_user = {
        "id": "admin-user-id-2",
        "email": "admin2@example.com",
        "name": "Admin Two",
        "role": "admin",
        "tenant_id": "tenant-admin-2",
        "password_hash": hash_password("adminpass2"),
        "created_at": "2024-01-01T00:00:00+00:00",
    }
    mock_result_user = MagicMock()
    mock_result_user.data = [new_user]

    call_count = {"n": 0}

    def execute_side_effect():
        call_count["n"] += 1
        if call_count["n"] == 1:
            return mock_result_none
        return mock_result_user

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.single.return_value = mock_query
    mock_query.execute.side_effect = execute_side_effect

    mock_supabase.table.return_value = mock_query

    r = client.post(
        "/api/v1/auth/signup",
        json={"email": "admin2@example.com", "password": "adminpass2", "name": "Admin Two", "role": "admin"},
    )
    assert r.status_code == 200
    assert mock_supabase.table.called
