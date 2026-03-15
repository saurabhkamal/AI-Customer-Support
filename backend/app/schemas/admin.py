from typing import Optional

from pydantic import BaseModel


class AgentResponse(BaseModel):
    id: str
    user_id: str
    email: str
    name: str
    status: str
    active_tickets: int = 0
    skills: list[str] = []
    tenant_id: str
    created_at: str


class UpdateAgentRequest(BaseModel):
    status: Optional[str] = None
    skills: Optional[list[str]] = None


class AIConfigResponse(BaseModel):
    model: str
    temperature: float
    max_tokens: int
    system_prompt: str
    rag_top_k: int


class UpdateAIConfigRequest(BaseModel):
    model: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    system_prompt: Optional[str] = None
    rag_top_k: Optional[int] = None
