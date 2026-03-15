import pytest
from unittest.mock import MagicMock


def _setup_analytics_mocks(mock_supabase):
    """Setup mocks for all analytics DB calls."""
    count_result = MagicMock()
    count_result.data = []
    count_result.count = 5

    list_result = MagicMock()
    list_result.data = []
    list_result.count = 0

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.gte.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.execute.return_value = count_result

    mock_supabase.table.return_value = mock_query
    return mock_query


# ---------------------------------------------------------------------------
# GET /analytics/dashboard
# ---------------------------------------------------------------------------

def test_dashboard_admin_success(client, mock_supabase, auth_headers_admin):
    _setup_analytics_mocks(mock_supabase)

    r = client.get("/api/v1/analytics/dashboard", headers=auth_headers_admin)
    assert r.status_code == 200


def test_dashboard_returns_metrics_fields(client, mock_supabase, auth_headers_admin):
    _setup_analytics_mocks(mock_supabase)

    r = client.get("/api/v1/analytics/dashboard", headers=auth_headers_admin)
    assert r.status_code == 200
    body = r.json()

    required_fields = [
        "total_tickets",
        "open_tickets",
        "resolved_today",
        "avg_resolution_time_hours",
        "csat_score",
        "ai_resolution_rate",
        "active_conversations",
    ]
    for field in required_fields:
        assert field in body, f"Missing field: {field}"

    assert isinstance(body["total_tickets"], int)
    assert isinstance(body["open_tickets"], int)
    assert isinstance(body["resolved_today"], int)
    assert isinstance(body["avg_resolution_time_hours"], float)
    assert isinstance(body["csat_score"], float)
    assert isinstance(body["ai_resolution_rate"], float)
    assert isinstance(body["active_conversations"], int)


def test_dashboard_agent_rejected(client, auth_headers_agent):
    r = client.get("/api/v1/analytics/dashboard", headers=auth_headers_agent)
    assert r.status_code == 403


def test_dashboard_customer_rejected(client, auth_headers_customer):
    r = client.get("/api/v1/analytics/dashboard", headers=auth_headers_customer)
    assert r.status_code == 403
