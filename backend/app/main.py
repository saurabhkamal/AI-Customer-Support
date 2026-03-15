from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exceptions import AppException, app_exception_handler
from app.core.middleware import RequestContextMiddleware
from app.routes import admin, analytics, auth, chat, conversations, copilot, health, knowledge, tickets

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
)

app = FastAPI(
    title="Euron AI Customer Support Copilot API",
    version="1.0.0",
    description="Backend API for the Euron AI Customer Support Copilot platform.",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestContextMiddleware)

# Exception handlers
app.add_exception_handler(AppException, app_exception_handler)

# Routers — all prefixed /api/v1
prefix = "/api/v1"
app.include_router(health.router, prefix=prefix)
app.include_router(auth.router, prefix=prefix + "/auth", tags=["auth"])
app.include_router(chat.router, prefix=prefix + "/chat", tags=["chat"])
app.include_router(tickets.router, prefix=prefix + "/tickets", tags=["tickets"])
app.include_router(conversations.router, prefix=prefix + "/conversations", tags=["conversations"])
app.include_router(knowledge.router, prefix=prefix + "/knowledge", tags=["knowledge"])
app.include_router(copilot.router, prefix=prefix + "/copilot", tags=["copilot"])
app.include_router(admin.router, prefix=prefix + "/admin", tags=["admin"])
app.include_router(analytics.router, prefix=prefix + "/analytics", tags=["analytics"])
