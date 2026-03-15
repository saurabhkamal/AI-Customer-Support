from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.core.security import get_current_user
from app.integrations.supabase_client import get_supabase
from app.repositories.agent_repo import AgentRepository
from app.repositories.ticket_repo import TicketRepository
from app.schemas.tickets import (
    CreateTicketRequest,
    TicketMessageRequest,
    TicketMessageResponse,
    TicketResponse,
    UpdateTicketRequest,
)
from app.services.ticket_service import TicketService

router = APIRouter()
logger = logging.getLogger(__name__)


def get_ticket_service() -> TicketService:
    db = get_supabase()
    return TicketService(
        ticket_repo=TicketRepository(db),
        agent_repo=AgentRepository(db),
    )


@router.get("/", response_model=list[TicketResponse])
async def list_tickets(
    status: Optional[str] = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: dict = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    return await ticket_service.list_tickets(
        tenant_id=user["tenant_id"],
        user_id=user["user_id"],
        role=user["role"],
        status=status,
        limit=limit,
        offset=offset,
    )


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: str,
    user: dict = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    return await ticket_service.get_ticket(
        ticket_id=ticket_id,
        tenant_id=user["tenant_id"],
        user_id=user["user_id"],
        role=user["role"],
    )


@router.post("/", response_model=TicketResponse, status_code=201)
async def create_ticket(
    body: CreateTicketRequest,
    user: dict = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    return await ticket_service.create_ticket(
        data=body.model_dump(exclude_none=True),
        customer_id=user["user_id"],
        tenant_id=user["tenant_id"],
    )


@router.patch("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: str,
    body: UpdateTicketRequest,
    user: dict = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    return await ticket_service.update_ticket(
        ticket_id=ticket_id,
        data=body.model_dump(exclude_none=True),
        tenant_id=user["tenant_id"],
        user_id=user["user_id"],
        role=user["role"],
    )


@router.get("/{ticket_id}/messages", response_model=list[TicketMessageResponse])
async def get_messages(
    ticket_id: str,
    user: dict = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    return await ticket_service.get_messages(
        ticket_id=ticket_id,
        tenant_id=user["tenant_id"],
    )


@router.post("/{ticket_id}/messages", response_model=TicketMessageResponse, status_code=201)
async def add_message(
    ticket_id: str,
    body: TicketMessageRequest,
    user: dict = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    return await ticket_service.add_message(
        ticket_id=ticket_id,
        content=body.content,
        role=body.role,
        tenant_id=user["tenant_id"],
    )
