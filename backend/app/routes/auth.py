from __future__ import annotations

import logging

from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.integrations.supabase_client import get_supabase
from app.repositories.agent_repo import AgentRepository
from app.repositories.user_repo import UserRepository
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    SignupRequest,
    TokenResponse,
    UserResponse,
)
from app.services.auth_service import AuthService

router = APIRouter()
logger = logging.getLogger(__name__)


def get_auth_service() -> AuthService:
    db = get_supabase()
    return AuthService(
        user_repo=UserRepository(db),
        agent_repo=AgentRepository(db),
        db=db,
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    return await auth_service.login(body.email, body.password)


@router.post("/signup", response_model=TokenResponse)
async def signup(
    body: SignupRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    return await auth_service.signup(body.email, body.password, body.name, body.role)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    body: RefreshRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    return await auth_service.refresh(body.refresh_token)


@router.get("/me", response_model=UserResponse)
async def me(
    user: dict = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service),
):
    user_data = await auth_service.get_me(user["user_id"])
    return UserResponse(
        id=user_data["id"],
        email=user_data["email"],
        name=user_data["name"],
        role=user_data["role"],
        tenant_id=user_data["tenant_id"],
        created_at=user_data.get("created_at", ""),
    )
