from __future__ import annotations

import asyncio
import logging

from app.repositories.conversation_repo import ConversationRepository
from app.repositories.ticket_repo import TicketRepository

logger = logging.getLogger(__name__)


class AnalyticsService:
    def __init__(
        self,
        ticket_repo: TicketRepository,
        conversation_repo: ConversationRepository,
    ):
        self.ticket_repo = ticket_repo
        self.conversation_repo = conversation_repo

    async def get_dashboard_metrics(self, tenant_id: str) -> dict:
        """Aggregate metrics in parallel."""
        (
            total_tickets,
            open_tickets,
            resolved_today,
            avg_resolution_time,
            active_conversations,
        ) = await asyncio.gather(
            self._count_all_tickets(tenant_id),
            self.ticket_repo.count_by_status(tenant_id, "open"),
            self.ticket_repo.count_resolved_today(tenant_id),
            self.ticket_repo.get_avg_resolution_time_hours(tenant_id),
            self.conversation_repo.count_active(tenant_id),
        )

        return {
            "total_tickets": total_tickets,
            "open_tickets": open_tickets,
            "resolved_today": resolved_today,
            "avg_resolution_time_hours": avg_resolution_time,
            "csat_score": 4.2,  # placeholder
            "ai_resolution_rate": 0.68,  # placeholder
            "active_conversations": active_conversations,
        }

    async def _count_all_tickets(self, tenant_id: str) -> int:
        try:
            tickets = await self.ticket_repo.list(tenant_id, limit=1, offset=0)
            # Use count from status breakdown
            statuses = ["open", "in_progress", "resolved", "closed"]
            counts = await asyncio.gather(
                *[self.ticket_repo.count_by_status(tenant_id, s) for s in statuses]
            )
            return sum(counts)
        except Exception as e:
            logger.error(f"_count_all_tickets failed: {e}")
            return 0
