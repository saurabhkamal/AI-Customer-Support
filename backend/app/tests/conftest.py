import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, MagicMock, patch

from app.main import app
from app.core.security import create_access_token


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def make_token(
    role: str,
    user_id: str = "user-123",
    tenant_id: str = "tenant-123",
) -> str:
    return create_access_token({"sub": user_id, "role": role, "tenant_id": tenant_id})


@pytest.fixture
def admin_token():
    return make_token("admin", "admin-123")


@pytest.fixture
def agent_token():
    return make_token("agent", "agent-123")


@pytest.fixture
def customer_token():
    return make_token("customer", "customer-123")


@pytest.fixture
def auth_headers_admin(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def auth_headers_agent(agent_token):
    return {"Authorization": f"Bearer {agent_token}"}


@pytest.fixture
def auth_headers_customer(customer_token):
    return {"Authorization": f"Bearer {customer_token}"}


def _build_mock_client():
    """Build a fluent Supabase mock client with query chain."""
    mock_result = MagicMock()
    mock_result.data = []
    mock_result.count = 0

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.delete.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.neq.return_value = mock_query
    mock_query.gte.return_value = mock_query
    mock_query.lte.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.single.return_value = mock_query
    mock_query.is_.return_value = mock_query
    mock_query.execute.return_value = mock_result
    mock_query.rpc.return_value = mock_query

    mock_client = MagicMock()
    mock_client.table.return_value = mock_query
    mock_client.rpc.return_value = mock_query

    return mock_client


# All modules that import get_supabase directly
_SUPABASE_PATCH_TARGETS = [
    "app.integrations.supabase_client.get_supabase",
    "app.routes.auth.get_supabase",
    "app.routes.chat.get_supabase",
    "app.routes.tickets.get_supabase",
    "app.routes.conversations.get_supabase",
    "app.routes.knowledge.get_supabase",
    "app.routes.copilot.get_supabase",
    "app.routes.admin.get_supabase",
    "app.routes.analytics.get_supabase",
    "app.workers.ingestion_worker.get_supabase",
]


@pytest.fixture(autouse=True)
def mock_supabase():
    mock_client = _build_mock_client()

    patchers = [patch(target, return_value=mock_client) for target in _SUPABASE_PATCH_TARGETS]
    for p in patchers:
        p.start()

    yield mock_client

    for p in patchers:
        p.stop()


@pytest.fixture(autouse=True)
def mock_redis():
    with patch("app.integrations.redis_client.get_redis", return_value=None):
        yield


_OPENAI_CHAT_TARGETS = [
    "app.integrations.openai_client.chat_completion",
    "app.services.rag_service.chat_completion",
    "app.services.copilot_service.chat_completion",
]

_OPENAI_EMBED_TARGETS = [
    "app.integrations.openai_client.generate_embedding",
    "app.services.rag_service.generate_embedding",
    "app.workers.ingestion_worker.generate_embedding",
]


@pytest.fixture(autouse=True)
def mock_openai():
    mock_chat = AsyncMock(return_value="AI response")
    mock_embed = AsyncMock(return_value=[0.1] * 1536)

    chat_patchers = [patch(t, mock_chat) for t in _OPENAI_CHAT_TARGETS]
    embed_patchers = [patch(t, mock_embed) for t in _OPENAI_EMBED_TARGETS]

    all_patchers = chat_patchers + embed_patchers
    for p in all_patchers:
        p.start()

    yield {"chat": mock_chat, "embed": mock_embed}

    for p in all_patchers:
        p.stop()
