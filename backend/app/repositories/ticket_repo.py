from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.core.exceptions import NotFoundException, ServiceException

logger = logging.getLogger(__name__)


class TicketRepository:
    def __init__(self, db):
        self.db = db

    async def list(
        self,
        tenant_id: str,
        status: str = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[dict]:
        try:
            query = (
                self.db.table("tickets")
                .select("*")
                .eq("tenant_id", tenant_id)
                .order("created_at", desc=True)
                .limit(limit)
                .offset(offset)
            )
            if status:
                query = query.eq("status", status)
            result = query.execute()
            return result.data or []
        except Exception as e:
            logger.error(f"list tickets failed: {e}")
            raise ServiceException(f"Failed to list tickets: {e}")

    async def get_by_id(self, ticket_id: str, tenant_id: str) -> dict | None:
        try:
            result = (
                self.db.table("tickets")
                .select("*")
                .eq("id", ticket_id)
                .eq("tenant_id", tenant_id)
                .single()
                .execute()
            )
            return result.data
        except Exception as e:
            if "PGRST116" in str(e) or "No rows" in str(e):
                return None
            logger.error(f"get_by_id ticket {ticket_id} failed: {e}")
            raise ServiceException(f"Failed to fetch ticket: {e}")

    async def create(self, data: dict) -> dict:
        try:
            result = self.db.table("tickets").insert(data).execute()
            if not result.data:
                raise ServiceException("Ticket creation returned no data")
            return result.data[0] if isinstance(result.data, list) else result.data
        except ServiceException:
            raise
        except Exception as e:
            logger.error(f"create ticket failed: {e}")
            raise ServiceException(f"Failed to create ticket: {e}")

    async def update(self, ticket_id: str, tenant_id: str, data: dict) -> dict:
        try:
            result = (
                self.db.table("tickets")
                .update(data)
                .eq("id", ticket_id)
                .eq("tenant_id", tenant_id)
                .execute()
            )
            if not result.data:
                raise NotFoundException("Ticket", ticket_id)
            return result.data[0] if isinstance(result.data, list) else result.data
        except (NotFoundException, ServiceException):
            raise
        except Exception as e:
            logger.error(f"update ticket {ticket_id} failed: {e}")
            raise ServiceException(f"Failed to update ticket: {e}")

    async def count_by_status(self, tenant_id: str, status: str) -> int:
        try:
            result = (
                self.db.table("tickets")
                .select("id", count="exact")
                .eq("tenant_id", tenant_id)
                .eq("status", status)
                .execute()
            )
            return result.count or 0
        except Exception as e:
            logger.error(f"count_by_status failed: {e}")
            return 0

    async def count_resolved_today(self, tenant_id: str) -> int:
        try:
            today = datetime.now(timezone.utc).date().isoformat()
            result = (
                self.db.table("tickets")
                .select("id", count="exact")
                .eq("tenant_id", tenant_id)
                .eq("status", "resolved")
                .gte("closed_at", today)
                .execute()
            )
            return result.count or 0
        except Exception as e:
            logger.error(f"count_resolved_today failed: {e}")
            return 0

    async def get_avg_resolution_time_hours(self, tenant_id: str) -> float:
        try:
            result = (
                self.db.table("tickets")
                .select("created_at, closed_at")
                .eq("tenant_id", tenant_id)
                .eq("status", "resolved")
                .execute()
            )
            tickets = result.data or []
            if not tickets:
                return 0.0
            total_hours = 0.0
            count = 0
            for t in tickets:
                if t.get("created_at") and t.get("closed_at"):
                    try:
                        created = datetime.fromisoformat(t["created_at"].replace("Z", "+00:00"))
                        closed = datetime.fromisoformat(t["closed_at"].replace("Z", "+00:00"))
                        diff_hours = (closed - created).total_seconds() / 3600
                        total_hours += diff_hours
                        count += 1
                    except Exception:
                        continue
            return round(total_hours / count, 2) if count > 0 else 0.0
        except Exception as e:
            logger.error(f"get_avg_resolution_time_hours failed: {e}")
            return 0.0

    async def list_by_agent(
        self,
        agent_id: str,
        tenant_id: str,
        status: str = None,
    ) -> list[dict]:
        try:
            query = (
                self.db.table("tickets")
                .select("*")
                .eq("assigned_agent_id", agent_id)
                .eq("tenant_id", tenant_id)
                .order("created_at", desc=True)
            )
            if status:
                query = query.eq("status", status)
            result = query.execute()
            return result.data or []
        except Exception as e:
            logger.error(f"list_by_agent failed: {e}")
            raise ServiceException(f"Failed to list tickets by agent: {e}")

    async def get_messages(self, ticket_id: str, tenant_id: str) -> list[dict]:
        try:
            # Verify ticket belongs to tenant
            ticket = await self.get_by_id(ticket_id, tenant_id)
            if not ticket:
                raise NotFoundException("Ticket", ticket_id)
            result = (
                self.db.table("ticket_messages")
                .select("*")
                .eq("ticket_id", ticket_id)
                .order("created_at")
                .execute()
            )
            return result.data or []
        except (NotFoundException, ServiceException):
            raise
        except Exception as e:
            logger.error(f"get_messages for ticket {ticket_id} failed: {e}")
            raise ServiceException(f"Failed to fetch ticket messages: {e}")

    async def add_message(self, ticket_id: str, data: dict) -> dict:
        try:
            result = (
                self.db.table("ticket_messages")
                .insert({"ticket_id": ticket_id, **data})
                .execute()
            )
            if not result.data:
                raise ServiceException("Message creation returned no data")
            return result.data[0] if isinstance(result.data, list) else result.data
        except ServiceException:
            raise
        except Exception as e:
            logger.error(f"add_message to ticket {ticket_id} failed: {e}")
            raise ServiceException(f"Failed to add ticket message: {e}")
