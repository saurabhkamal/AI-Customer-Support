from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from app.core.exceptions import UnauthorizedException, ValidationException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.repositories.agent_repo import AgentRepository
from app.repositories.user_repo import UserRepository

logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, user_repo: UserRepository, agent_repo: AgentRepository, db=None):
        self.user_repo = user_repo
        self.agent_repo = agent_repo
        self.db = db

    def _build_token_response(self, user: dict) -> dict:
        token_data = {
            "sub": user["id"],
            "role": user["role"],
            "tenant_id": user["tenant_id"],
        }
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user["id"],
                "email": user["email"],
                "name": user["name"],
                "role": user["role"],
                "tenant_id": user["tenant_id"],
                "created_at": user.get("created_at", ""),
            },
        }

    async def login(self, email: str, password: str) -> dict:
        """
        1. user_repo.get_by_email(email)
        2. verify_password
        3. create_access_token + create_refresh_token
        4. Return TokenResponse dict
        """
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise UnauthorizedException("Invalid email or password")

        if not verify_password(password, user.get("password_hash", "")):
            raise UnauthorizedException("Invalid email or password")

        return self._build_token_response(user)

    async def signup(self, email: str, password: str, name: str, role: str) -> dict:
        """
        1. Check email not already taken
        2. Create tenant record in Supabase (tenants table)
        3. hash_password
        4. user_repo.create({email, name, role, password_hash, tenant_id})
        5. If role=='agent': create agent record in agents table
        6. Return TokenResponse
        """
        existing = await self.user_repo.get_by_email(email)
        if existing:
            raise ValidationException("Email already registered")

        now = datetime.now(timezone.utc).isoformat()
        tenant_id = str(uuid.uuid4())

        # Create tenant record
        if self.db:
            try:
                self.db.table("tenants").insert(
                    {
                        "id": tenant_id,
                        "name": f"{name}'s Organization",
                        "created_at": now,
                        "updated_at": now,
                    }
                ).execute()
            except Exception as e:
                logger.warning(f"Failed to create tenant record: {e}")

        password_hash = hash_password(password)
        user_id = str(uuid.uuid4())
        user_data = {
            "id": user_id,
            "email": email,
            "name": name,
            "role": role,
            "password_hash": password_hash,
            "tenant_id": tenant_id,
            "created_at": now,
            "updated_at": now,
        }
        user = await self.user_repo.create(user_data)

        # If agent or admin: create agent record
        if role in ("agent", "admin"):
            try:
                await self.agent_repo.create(
                    {
                        "id": str(uuid.uuid4()),
                        "user_id": user["id"],
                        "tenant_id": tenant_id,
                        "status": "available",
                        "active_tickets": 0,
                        "skills": [],
                        "created_at": now,
                        "updated_at": now,
                    }
                )
            except Exception as e:
                logger.warning(f"Failed to create agent record for user {user['id']}: {e}")

        return self._build_token_response(user)

    async def refresh(self, refresh_token: str) -> dict:
        """Decode refresh token, issue new access token."""
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise UnauthorizedException("Invalid token type for refresh")

        user_id = payload.get("sub")
        if not user_id:
            raise UnauthorizedException("Token missing user id")

        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise UnauthorizedException("User not found")

        return self._build_token_response(user)

    async def get_me(self, user_id: str) -> dict:
        """user_repo.get_by_id(user_id)"""
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise UnauthorizedException("User not found")
        return user
