from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Supabase
    supabase_url: str = "https://placeholder.supabase.co"
    supabase_anon_key: str = "placeholder"
    supabase_service_role_key: str = "placeholder"
    database_url: str = ""

    # EURI API
    euri_api_key: str = "placeholder"
    euri_base_url: str = "https://api.euron.one/api/v1/euri"

    # Redis
    redis_url: str = "redis://localhost:6379"

    # Auth
    jwt_secret: str = "changeme-secret-key-for-development-only"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 30

    # App
    app_env: str = "development"
    frontend_url: str = "http://localhost:3000"

    # AI defaults — reads EURI_MODEL, EURI_EMBEDDING_MODEL, etc. from .env
    euri_model: str = "gpt-4o-mini"
    euri_embedding_model: str = "text-embedding-3-small"
    euri_temperature: float = 0.7
    euri_max_tokens: int = 1024
    rag_top_k: int = 5
    chunk_size: int = 500
    chunk_overlap: int = 50

    # Aliases for internal use
    @property
    def default_model(self) -> str:
        return self.euri_model

    @property
    def default_temperature(self) -> float:
        return self.euri_temperature

    @property
    def default_max_tokens(self) -> int:
        return self.euri_max_tokens

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"


settings = Settings()
