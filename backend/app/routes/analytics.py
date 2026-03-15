from __future__ import annotations

import logging

from fastapi import APIRouter, Depends

from app.core.security import require_role
from app.integrations.supabase_client import get_supabase
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.ticket_repo import TicketRepository
from app.schemas.analytics import DashboardMetrics
from app.services.analytics_service import AnalyticsService

router = APIRouter()
logger = logging.getLogger(__name__)


def get_analytics_service() -> AnalyticsService:
    db = get_supabase()
    return AnalyticsService(
        ticket_repo=TicketRepository(db),
        conversation_repo=ConversationRepository(db),
    )


@router.get("/dashboard", response_model=DashboardMetrics)
async def get_dashboard(
    user: dict = Depends(require_role("admin")),
    service: AnalyticsService = Depends(get_analytics_service),
):
    return await service.get_dashboard_metrics(tenant_id=user["tenant_id"])
