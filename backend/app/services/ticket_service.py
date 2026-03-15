from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.core.exceptions import ForbiddenException, NotFoundException
from app.repositories.agent_repo import AgentRepository
from app.repositories.ticket_repo import TicketRepository

logger = logging.getLogger(__name__)


class TicketService:
    def __init__(self, ticket_repo: TicketRepository, agent_repo: AgentRepository):
        self.ticket_repo = ticket_repo
        self.agent_repo = agent_repo

    async def list_tickets(
        self,
        tenant_id: str,
        user_id: str,
        role: str,
        status: str = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[dict]:
        """Admin/agent: see all; customer: see own only."""
        if role == "customer":
            # For customers, fetch all then filter by customer_id
            tickets = await self.ticket_repo.list(tenant_id, status, limit, offset)
            return [t for t in tickets if t.get("customer_id") == user_id]
        return await self.ticket_repo.list(tenant_id, status, limit, offset)

    async def get_ticket(
        self,
        ticket_id: str,
        tenant_id: str,
        user_id: str,
        role: str,
    ) -> dict:
        ticket = await self.ticket_repo.get_by_id(ticket_id, tenant_id)
        if not ticket:
            raise NotFoundException("Ticket", ticket_id)
        if role == "customer" and ticket.get("customer_id") != user_id:
            raise ForbiddenException("You do not have access to this ticket")
        return ticket

    async def create_ticket(
        self,
        data: dict,
        customer_id: str,
        tenant_id: str,
    ) -> dict:
        """
        1. Create ticket record
        2. Auto-assign: get_available() -> pick first (least active_tickets)
        3. increment_active_tickets on assigned agent
        4. Return ticket
        """
        now = datetime.now(timezone.utc).isoformat()
        ticket_data = {
            **data,
            "customer_id": customer_id,
            "tenant_id": tenant_id,
            "status": "open",
            "created_at": now,
            "updated_at": now,
        }

        # Auto-assign to available agent
        available_agents = await self.agent_repo.get_available(tenant_id)
        if available_agents:
            assigned_agent = available_agents[0]
            ticket_data["assigned_agent_id"] = assigned_agent["id"]

        ticket = await self.ticket_repo.create(ticket_data)

        if ticket_data.get("assigned_agent_id"):
            await self.agent_repo.increment_active_tickets(ticket_data["assigned_agent_id"])

        return ticket

    async def update_ticket(
        self,
        ticket_id: str,
        data: dict,
        tenant_id: str,
        user_id: str,
        role: str,
    ) -> dict:
        """
        If status -> closed/resolved: set closed_at = now
        If assignee changed: decrement old, increment new
        """
        ticket = await self.ticket_repo.get_by_id(ticket_id, tenant_id)
        if not ticket:
            raise NotFoundException("Ticket", ticket_id)

        if role == "customer" and ticket.get("customer_id") != user_id:
            raise ForbiddenException("You do not have access to this ticket")

        update_data = {k: v for k, v in data.items() if v is not None}
        update_data["updated_at"] = datetime.now(timezone.utc).isoformat()

        # Handle status change to closed/resolved
        new_status = update_data.get("status")
        if new_status in ("closed", "resolved"):
            update_data["closed_at"] = datetime.now(timezone.utc).isoformat()

        # Handle agent reassignment
        old_agent_id = ticket.get("assigned_agent_id")
        new_agent_id = update_data.get("assigned_agent_id")
        if new_agent_id and new_agent_id != old_agent_id:
            if old_agent_id:
                await self.agent_repo.decrement_active_tickets(old_agent_id)
            await self.agent_repo.increment_active_tickets(new_agent_id)

        return await self.ticket_repo.update(ticket_id, tenant_id, update_data)

    async def get_messages(self, ticket_id: str, tenant_id: str) -> list[dict]:
        return await self.ticket_repo.get_messages(ticket_id, tenant_id)

    async def add_message(
        self,
        ticket_id: str,
        content: str,
        role: str,
        tenant_id: str,
    ) -> dict:
        # Verify ticket exists
        ticket = await self.ticket_repo.get_by_id(ticket_id, tenant_id)
        if not ticket:
            raise NotFoundException("Ticket", ticket_id)

        now = datetime.now(timezone.utc).isoformat()
        return await self.ticket_repo.add_message(
            ticket_id,
            {"role": role, "content": content, "created_at": now},
        )
