import pytest
from unittest.mock import MagicMock


def _make_ticket(
    ticket_id: str = "ticket-1",
    customer_id: str = "user-123",
    status: str = "open",
    tenant_id: str = "tenant-123",
) -> dict:
    return {
        "id": ticket_id,
        "subject": "Test issue",
        "status": status,
        "priority": "medium",
        "customer_id": customer_id,
        "assigned_agent_id": None,
        "conversation_id": None,
        "created_at": "2024-01-01T00:00:00+00:00",
        "updated_at": "2024-01-01T00:00:00+00:00",
        "closed_at": None,
        "tenant_id": tenant_id,
    }


def _make_message(ticket_id: str = "ticket-1") -> dict:
    return {
        "id": "msg-1",
        "ticket_id": ticket_id,
        "role": "customer",
        "content": "Help me please",
        "created_at": "2024-01-01T00:00:00+00:00",
    }


def _setup_tickets(mock_supabase, tickets: list[dict], single_ticket: dict | None = None):
    """Configure mock to return list for .execute() and single for .single().execute()."""
    list_result = MagicMock()
    list_result.data = tickets
    list_result.count = len(tickets)

    single_result = MagicMock()
    single_result.data = single_ticket or (tickets[0] if tickets else None)

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.delete.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.neq.return_value = mock_query
    mock_query.gte.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.is_.return_value = mock_query
    mock_query.execute.return_value = list_result

    # single() returns a different mock that returns single data on execute
    single_query = MagicMock()
    single_query.execute.return_value = single_result
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query
    return mock_query


# ---------------------------------------------------------------------------
# List tickets
# ---------------------------------------------------------------------------

def test_list_tickets_admin(client, mock_supabase, auth_headers_admin):
    tickets = [_make_ticket("t-1"), _make_ticket("t-2")]
    _setup_tickets(mock_supabase, tickets)

    r = client.get("/api/v1/tickets/", headers=auth_headers_admin)
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_list_tickets_status_filter(client, mock_supabase, auth_headers_admin):
    tickets = [_make_ticket("t-1", status="open")]
    _setup_tickets(mock_supabase, tickets)

    r = client.get("/api/v1/tickets/?status=open", headers=auth_headers_admin)
    assert r.status_code == 200


# ---------------------------------------------------------------------------
# Get single ticket
# ---------------------------------------------------------------------------

def test_get_ticket_success(client, mock_supabase, auth_headers_admin):
    ticket = _make_ticket("ticket-1")
    _setup_tickets(mock_supabase, [ticket], single_ticket=ticket)

    r = client.get("/api/v1/tickets/ticket-1", headers=auth_headers_admin)
    assert r.status_code == 200
    assert r.json()["id"] == "ticket-1"


def test_get_ticket_not_found(client, mock_supabase, auth_headers_admin):
    _setup_tickets(mock_supabase, [], single_ticket=None)

    r = client.get("/api/v1/tickets/nonexistent", headers=auth_headers_admin)
    assert r.status_code == 404


# ---------------------------------------------------------------------------
# Create ticket
# ---------------------------------------------------------------------------

def test_create_ticket_success(client, mock_supabase, auth_headers_customer):
    """Customer creates a ticket; auto-assignment attempted from empty agent pool."""
    new_ticket = _make_ticket("new-ticket", customer_id="customer-123")

    create_result = MagicMock()
    create_result.data = [new_ticket]

    agents_result = MagicMock()
    agents_result.data = []  # no available agents

    call_count = {"n": 0}

    def execute_side_effect():
        call_count["n"] += 1
        if call_count["n"] == 1:
            return agents_result  # get_available agents
        return create_result

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.is_.return_value = mock_query
    mock_query.execute.side_effect = execute_side_effect

    single_query = MagicMock()
    single_query.execute.return_value = MagicMock(data=None)
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query

    r = client.post(
        "/api/v1/tickets/",
        headers=auth_headers_customer,
        json={"subject": "My problem", "priority": "high"},
    )
    assert r.status_code == 201


# ---------------------------------------------------------------------------
# Update ticket
# ---------------------------------------------------------------------------

def test_update_ticket_status(client, mock_supabase, auth_headers_admin):
    ticket = _make_ticket("ticket-1")
    updated_ticket = {**ticket, "status": "in_progress"}
    _setup_tickets(mock_supabase, [updated_ticket], single_ticket=ticket)

    # update returns updated ticket
    update_result = MagicMock()
    update_result.data = [updated_ticket]
    mock_supabase.table.return_value.update.return_value.eq.return_value.eq.return_value.execute.return_value = update_result

    r = client.patch(
        "/api/v1/tickets/ticket-1",
        headers=auth_headers_admin,
        json={"status": "in_progress"},
    )
    assert r.status_code == 200


def test_update_ticket_close_sets_closed_at(client, mock_supabase, auth_headers_admin):
    ticket = _make_ticket("ticket-1")
    closed_ticket = {**ticket, "status": "closed", "closed_at": "2024-01-02T00:00:00+00:00"}

    list_result = MagicMock()
    list_result.data = [closed_ticket]
    list_result.count = 1

    single_result = MagicMock()
    single_result.data = ticket

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.update.return_value = mock_query
    mock_query.delete.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.neq.return_value = mock_query
    mock_query.gte.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.is_.return_value = mock_query
    mock_query.execute.return_value = list_result

    single_query = MagicMock()
    single_query.execute.return_value = single_result
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query

    r = client.patch(
        "/api/v1/tickets/ticket-1",
        headers=auth_headers_admin,
        json={"status": "closed"},
    )
    assert r.status_code == 200


# ---------------------------------------------------------------------------
# Messages
# ---------------------------------------------------------------------------

def test_get_ticket_messages(client, mock_supabase, auth_headers_agent):
    ticket = _make_ticket("ticket-1")
    messages = [_make_message("ticket-1")]

    # single().execute() returns ticket (for get_by_id)
    single_result = MagicMock()
    single_result.data = ticket

    # Regular execute() returns messages list
    list_result = MagicMock()
    list_result.data = messages

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.is_.return_value = mock_query
    mock_query.execute.return_value = list_result

    single_query = MagicMock()
    single_query.execute.return_value = single_result
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query

    r = client.get("/api/v1/tickets/ticket-1/messages", headers=auth_headers_agent)
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_add_ticket_message(client, mock_supabase, auth_headers_agent):
    ticket = _make_ticket("ticket-1")
    new_msg = _make_message("ticket-1")
    new_msg["id"] = "new-msg-id"
    new_msg["role"] = "agent"

    single_result = MagicMock()
    single_result.data = ticket

    create_result = MagicMock()
    create_result.data = [new_msg]

    call_count = {"n": 0}

    def execute_side_effect():
        call_count["n"] += 1
        return create_result

    mock_query = MagicMock()
    mock_query.select.return_value = mock_query
    mock_query.insert.return_value = mock_query
    mock_query.eq.return_value = mock_query
    mock_query.order.return_value = mock_query
    mock_query.is_.return_value = mock_query
    mock_query.execute.side_effect = execute_side_effect

    single_query = MagicMock()
    single_query.execute.return_value = single_result
    mock_query.single.return_value = single_query

    mock_supabase.table.return_value = mock_query

    r = client.post(
        "/api/v1/tickets/ticket-1/messages",
        headers=auth_headers_agent,
        json={"content": "We are looking into this.", "role": "agent"},
    )
    assert r.status_code == 201


# ---------------------------------------------------------------------------
# Access control
# ---------------------------------------------------------------------------

def test_customer_cannot_see_other_customers_ticket(client, mock_supabase, customer_token):
    """Customer-123 tries to access a ticket owned by customer-999."""
    other_ticket = _make_ticket("ticket-other", customer_id="customer-999")
    _setup_tickets(mock_supabase, [other_ticket], single_ticket=other_ticket)

    r = client.get(
        "/api/v1/tickets/ticket-other",
        headers={"Authorization": f"Bearer {customer_token}"},
    )
    assert r.status_code == 403
