from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Path

from app.core.config import settings
from app.core.security import require_role
from app.integrations.supabase_client import get_supabase
from app.repositories.agent_repo import AgentRepository
from app.schemas.admin import (
    AgentResponse,
    AIConfigResponse,
    UpdateAgentRequest,
    UpdateAIConfigRequest,
)

router = APIRouter()
logger = logging.getLogger(__name__)

# In-memory AI config store
_ai_config: dict = {
    "model": settings.default_model,
    "temperature": settings.default_temperature,
    "max_tokens": settings.default_max_tokens,
    "system_prompt": "You are Euron, an AI customer support assistant. Be helpful, professional, and concise.",
    "rag_top_k": settings.rag_top_k,
}


def get_agent_repo() -> AgentRepository:
    db = get_supabase()
    return AgentRepository(db)


def _flatten_agent(agent: dict) -> dict:
    """Flatten nested user join data into agent dict."""
    user_data = agent.get("users") or {}
    if isinstance(user_data, dict):
        agent["email"] = user_data.get("email", agent.get("email", ""))
        agent["name"] = user_data.get("name", agent.get("name", ""))
    return agent


@router.get("/agents", response_model=list[AgentResponse])
async def list_agents(
    status: Optional[str] = None,
    user: dict = Depends(require_role("admin")),
    agent_repo: AgentRepository = Depends(get_agent_repo),
):
    agents = await agent_repo.list(tenant_id=user["tenant_id"], status=status)
    return [_flatten_agent(a) for a in agents]


@router.patch("/agents/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: str = Path(...),
    body: UpdateAgentRequest = ...,
    user: dict = Depends(require_role("admin")),
    agent_repo: AgentRepository = Depends(get_agent_repo),
):
    update_data = body.model_dump(exclude_none=True)
    agent = await agent_repo.update(
        agent_id=agent_id,
        tenant_id=user["tenant_id"],
        data=update_data,
    )
    return _flatten_agent(agent)


@router.get("/config/ai", response_model=AIConfigResponse)
async def get_ai_config(
    user: dict = Depends(require_role("admin")),
):
    return AIConfigResponse(**_ai_config)


@router.patch("/config/ai", response_model=AIConfigResponse)
async def update_ai_config(
    body: UpdateAIConfigRequest,
    user: dict = Depends(require_role("admin")),
):
    global _ai_config
    updates = body.model_dump(exclude_none=True)
    _ai_config.update(updates)
    logger.info(f"AI config updated by admin {user['user_id']}: {updates}")
    return AIConfigResponse(**_ai_config)
