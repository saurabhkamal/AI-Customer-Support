from __future__ import annotations

import logging

from app.core.exceptions import NotFoundException, ServiceException

logger = logging.getLogger(__name__)


class UserRepository:
    def __init__(self, db):
        self.db = db

    async def get_by_id(self, user_id: str) -> dict | None:
        try:
            result = (
                self.db.table("users")
                .select("*")
                .eq("id", user_id)
                .single()
                .execute()
            )
            return result.data
        except Exception as e:
            if "PGRST116" in str(e) or "No rows" in str(e):
                return None
            logger.error(f"get_by_id failed for user {user_id}: {e}")
            raise ServiceException(f"Failed to fetch user: {e}")

    async def get_by_email(self, email: str) -> dict | None:
        try:
            result = (
                self.db.table("users")
                .select("*")
                .eq("email", email)
                .single()
                .execute()
            )
            return result.data
        except Exception as e:
            if "PGRST116" in str(e) or "No rows" in str(e):
                return None
            logger.error(f"get_by_email failed for {email}: {e}")
            raise ServiceException(f"Failed to fetch user by email: {e}")

    async def create(self, data: dict) -> dict:
        try:
            result = self.db.table("users").insert(data).execute()
            if not result.data:
                raise ServiceException("User creation returned no data")
            return result.data[0] if isinstance(result.data, list) else result.data
        except ServiceException:
            raise
        except Exception as e:
            logger.error(f"create user failed: {e}")
            raise ServiceException(f"Failed to create user: {e}")

    async def update(self, user_id: str, data: dict) -> dict:
        try:
            result = (
                self.db.table("users")
                .update(data)
                .eq("id", user_id)
                .execute()
            )
            if not result.data:
                raise NotFoundException("User", user_id)
            return result.data[0] if isinstance(result.data, list) else result.data
        except (NotFoundException, ServiceException):
            raise
        except Exception as e:
            logger.error(f"update user {user_id} failed: {e}")
            raise ServiceException(f"Failed to update user: {e}")
