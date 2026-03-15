# Project Memory — Euron AI Customer Support Copilot

## Project Overview
- Product: Neo Bank — AI-powered customer support SaaS (MVP)
- Working directory: C:\Users\sharm\Desktop\DSProjects\customersupportomnichannel
- CLAUDE.md created at project root — authoritative reference for all development

## Key Files
- `CLAUDE.md` — Master reference: tech stack, MVP scope, architecture, design system, conventions
- `docs/PRD.md` — Full product requirements (many features are Post-MVP)
- `docs/ARCHITECTURE.md` — System architecture diagrams
- `docs/DB_SCHEMA.md` — Database table definitions
- `docs/API_SPEC.md` — API endpoint specifications
- `docs/DEPLOYMENT.md` — AWS deployment setup
- `.cursor/rules/*.mdc` — Cursor IDE rules (17 rule files)
- `prompts/prompt-history.md` — All session prompts logged here (mandatory)

## Tech Stack (MVP)
- Frontend: Next.js 16+, TypeScript strict, Tailwind CSS 4, Lucide React
- Backend: Python 3.11+, FastAPI 0.115+, Pydantic v2
- DB: Supabase (PostgreSQL + pgvector)
- Cache: Redis (graceful degradation — app works without it)
- AI: EURI API (OpenAI-compatible, base_url: https://api.euron.one/api/v1/euri)
- Auth: JWT (access + refresh tokens), bcrypt, RBAC (admin/agent/customer)
- Deploy: Docker, AWS ECS Fargate, ALB, S3

## MVP Features (Build These)
1. Auth & RBAC (login, signup, refresh, me)
2. AI Chatbot with RAG (REST + WebSocket)
3. Knowledge Base (CRUD, PDF upload, URL ingest, pgvector)
4. Smart Ticketing (CRUD, messages, auto-assign)
5. Agent Copilot (suggest reply, summarize, KB retrieval)
6. Admin Panel (agents CRUD, AI config)
7. Analytics Dashboard (metrics)
8. Agent UI (dashboard, inbox, tickets)

## Post-MVP (Do Not Build Yet)
- Twilio (WhatsApp, SMS, Email)
- Voice AI, Video support
- Native mobile app
- CRM integrations, Slack/Teams
- S3 file storage (metadata-only for MVP)
- Kafka, async ingestion queues
- Advanced analytics/charts, dark mode, multi-language

## Design System (Strict)
- Primary blue: #0A66C2 (hover: #004182)
- Background: #F3F6F8, Surface: #FFFFFF, Border: #E5E7EB
- Font: Inter (Google Fonts) — no decorative fonts
- Buttons: pill-shaped (rounded-full)
- Cards: white + border + rounded-lg — NO shadows
- Icons: Lucide React, outline style
- No emojis in product UI
- Transitions: 100-150ms ease only

## Prompt Saving Rule
- Every prompt MUST be saved to `prompts/prompt-history.md` before responding
- Format: ISO 8601 timestamp + exact prompt text + `---` separator
- Never skip, never delete existing entries

## Architecture Pattern
- Backend: Routes → Services → Repositories (strict, no skipping layers)
- Frontend: `useUser(role)` for auth guards, `lib/api.ts` for all API calls
- All DB queries scoped by `tenant_id`
- RBAC via `require_role()` FastAPI dependency
