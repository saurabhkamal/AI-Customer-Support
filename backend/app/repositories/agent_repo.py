from __future__ import annotations

import logging

from app.core.exceptions import NotFoundException, ServiceException

logger = logging.getLogger(__name__)


class AgentRepository:
    def __init__(self, db):
        self.db = db

    async def list(self, tenant_id: str, status: str = None) -> list[dict]:
        try:
            query = (
                self.db.table("agents")
                .select("*, users(email, name)")
                .eq("tenant_id", tenant_id)
                .order("created_at", desc=True)
            )
            if status:
                query = query.eq("status", status)
            result = query.execute()
            return result.data or []
        except Exception as e:
            logger.error(f"list agents failed: {e}")
            raise ServiceException(f"Failed to list agents: {e}")

    async def get_by_id(self, agent_id: str, tenant_id: str) -> dict | None:
        try:
            result = (
                self.db.table("agents")
                .select("*, users(email, name)")
                .eq("id", agent_id)
                .eq("tenant_id", tenant_id)
                .single()
                .execute()
            )
            return result.data
        except Exception as e:
            if "PGRST116" in str(e) or "No rows" in str(e):
                return None
            logger.error(f"get_by_id agent {agent_id} failed: {e}")
            raise ServiceException(f"Failed to fetch agent: {e}")

    async def get_by_user_id(self, user_id: str, tenant_id: str) -> dict | None:
        try:
            result = (
                self.db.table("agents")
                .select("*, users(email, name)")
                .eq("user_id", user_id)
                .eq("tenant_id", tenant_id)
                .single()
                .execute()
            )
            return result.data
        except Exception as e:
            if "PGRST116" in str(e) or "No rows" in str(e):
                return None
            logger.error(f"get_by_user_id agent {user_id} failed: {e}")
            raise ServiceException(f"Failed to fetch agent by user_id: {e}")

    async def create(self, data: dict) -> dict:
        try:
            result = self.db.table("agents").insert(data).execute()
            if not result.data:
                raise ServiceException("Agent creation returned no data")
            return result.data[0] if isinstance(result.data, list) else result.data
        except ServiceException:
            raise
        except Exception as e:
            logger.error(f"create agent failed: {e}")
            raise ServiceException(f"Failed to create agent: {e}")

    async def update(self, agent_id: str, tenant_id: str, data: dict) -> dict:
        try:
            result = (
                self.db.table("agents")
                .update(data)
                .eq("id", agent_id)
                .eq("tenant_id", tenant_id)
                .execute()
            )
            if not result.data:
                raise NotFoundException("Agent", agent_id)
            return result.data[0] if isinstance(result.data, list) else result.data
        except (NotFoundException, ServiceException):
            raise
        except Exception as e:
            logger.error(f"update agent {agent_id} failed: {e}")
            raise ServiceException(f"Failed to update agent: {e}")

    async def get_available(self, tenant_id: str) -> list[dict]:
        """Return agents with status='available', ordered by active_tickets ascending."""
        try:
            result = (
                self.db.table("agents")
                .select("*")
                .eq("tenant_id", tenant_id)
                .eq("status", "available")
                .order("active_tickets")
                .execute()
            )
            return result.data or []
        except Exception as e:
            logger.error(f"get_available agents failed: {e}")
            raise ServiceException(f"Failed to get available agents: {e}")

    async def increment_active_tickets(self, agent_id: str) -> None:
        try:
            # Fetch current count then increment
            result = (
                self.db.table("agents")
                .select("active_tickets")
                .eq("id", agent_id)
                .single()
                .execute()
            )
            current = result.data.get("active_tickets", 0) if result.data else 0
            self.db.table("agents").update({"active_tickets": current + 1}).eq(
                "id", agent_id
            ).execute()
        except Exception as e:
            logger.error(f"increment_active_tickets for agent {agent_id} failed: {e}")

    async def decrement_active_tickets(self, agent_id: str) -> None:
        try:
            result = (
                self.db.table("agents")
                .select("active_tickets")
                .eq("id", agent_id)
                .single()
                .execute()
            )
            current = result.data.get("active_tickets", 0) if result.data else 0
            new_count = max(0, current - 1)
            self.db.table("agents").update({"active_tickets": new_count}).eq(
                "id", agent_id
            ).execute()
        except Exception as e:
            logger.error(f"decrement_active_tickets for agent {agent_id} failed: {e}")
