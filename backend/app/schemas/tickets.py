from typing import Optional

from pydantic import BaseModel


class CreateTicketRequest(BaseModel):
    subject: str
    priority: str = "medium"  # low | medium | high | urgent
    conversation_id: Optional[str] = None
    description: Optional[str] = None


class UpdateTicketRequest(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    assigned_agent_id: Optional[str] = None


class TicketMessageRequest(BaseModel):
    content: str
    role: str = "agent"  # agent | customer


class TicketResponse(BaseModel):
    id: str
    subject: str
    status: str
    priority: str
    customer_id: str
    assigned_agent_id: Optional[str] = None
    conversation_id: Optional[str] = None
    created_at: str
    updated_at: str
    closed_at: Optional[str] = None
    tenant_id: str


class TicketMessageResponse(BaseModel):
    id: str
    ticket_id: str
    role: str
    content: str
    created_at: str
