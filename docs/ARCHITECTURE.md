# Architecture: AI Customer Support Copilot

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              Clients / Channels                                  │
│  User UI (Next.js) │ Admin Panel │ Native Mobile App │ WhatsApp/SMS/Email │ API │
└─────────────────────────────────────────────────────────────────────────────────┘
                                          │
                                          ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           API Gateway / Load Balancer (AWS)                      │
└─────────────────────────────────────────────────────────────────────────────────┘
                                          │
            ┌─────────────────────────────┼─────────────────────────────┐
            ▼                             ▼                             ▼
┌───────────────────────┐   ┌───────────────────────┐   ┌───────────────────────┐
│   FastAPI Backend     │   │   WebSocket Server     │   │   Webhook Handlers     │
│   REST + streaming    │   │   Real-time chat       │   │   Twilio, Integrations │
└───────────────────────┘   └───────────────────────┘   └───────────────────────┘
            │                             │                             │
            └─────────────────────────────┼─────────────────────────────┘
                                          ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              Service Layer                                       │
│  Chatbot │ Ticketing │ RAG │ NLP │ Agent Copilot │ Voice AI │ Integrations      │
└─────────────────────────────────────────────────────────────────────────────────┘
                                          │
            ┌─────────────────────────────┼─────────────────────────────┐
            ▼                             ▼                             ▼
┌───────────────────────┐   ┌───────────────────────┐   ┌───────────────────────┐
│   Supabase (Postgres) │   │   Redis                │   │   OpenAI API           │
│   + pgvector          │   │   Cache, Queues        │   │   LLM, Embeddings,     │
│   Conversations,      │   │   Session, Rate limit  │   │   Whisper, TTS         │
│   Tickets, KB         │   │                        │   │                        │
└───────────────────────┘   └───────────────────────┘   └───────────────────────┘
            │                             │
            └─────────────────────────────┼─────────────────────────────┘
                                          ▼
┌───────────────────────┐   ┌───────────────────────┐   ┌───────────────────────┐
│   Twilio              │   │   Kafka (optional)     │   │   External Integrations│
│   WhatsApp, SMS,      │   │   Event streaming      │   │   CRM, Zendesk, Jira   │
│   Email               │   │                        │   │   Slack, etc.          │
└───────────────────────┘   └───────────────────────┘   └───────────────────────┘
```

## Tech Stack Summary

| Layer | Technology |
|-------|------------|
| User Interface | Next.js, TypeScript |
| Admin Panel | Next.js, TypeScript |
| Mobile App | Native (React Native / Expo or Swift + Kotlin) |
| Backend | Python, FastAPI |
| Database | Supabase (PostgreSQL + pgvector) |
| Cache/Queue | Redis |
| Messaging | Twilio (WhatsApp, SMS, Email) |
| AI | OpenAI (embeddings, GPT, Whisper, TTS) |
| Real-time | WebSocket, Kafka (optional) |
| Deployment | AWS (ECS, ALB, etc.) |

## Core Components

### 1. Omni-Channel Ingress
- **Web Chat:** WebSocket + REST API
- **WhatsApp/SMS/Email:** Twilio webhooks → unified message handler
- **Slack/Teams:** OAuth + webhooks
- All messages map to a **unified conversation** with `channel` metadata

### 2. AI Chatbot + RAG
- Ingest: PDF, docs, FAQ, tickets → chunk → embed (OpenAI) → store in pgvector
- Retrieve: query embedding → similarity search → rerank → context assembly
- Generate: OpenAI completion with retrieved context

### 3. Voice AI
- **STT:** OpenAI Whisper (upload or streaming)
- **TTS:** OpenAI TTS for voice responses
- Call recording stored in object storage (e.g., S3); summaries generated post-call

### 4. Smart Ticketing
- Auto-create tickets from conversations
- NLP: intent, sentiment, urgency, topic
- Routing rules + agent assignment
- SLA tracking, duplicate detection

### 5. Agent Copilot
- Suggested replies from RAG + GPT
- Ticket summarization
- Troubleshooting steps; one-click responses

### 6. Customer Context Engine
- Lookup customer history, tickets, account
- Integration with CRM (Salesforce, HubSpot) for enrichment

## Directory Structure (Backend)

```
backend/
├── api/
│   ├── routes/          # chat, tickets, voice, webhooks
│   └── dependencies/
├── services/
│   ├── chatbot/
│   ├── ticketing/
│   ├── rag/
│   ├── nlp/
│   ├── agent_copilot/
│   └── voice/
├── repositories/
├── models/
├── schemas/
├── core/                # config, OpenAI, Twilio clients
├── integrations/        # Twilio, CRM, Zendesk, Jira, Slack
└── tests/
```

## Directory Structure (Interfaces)

```
frontend/                 # User Interface (web)
├── app/
├── components/          # chat, video, ticket views
├── features/
├── hooks/
├── lib/
├── services/
└── types/

admin/                    # Admin Panel (Next.js or frontend/app/admin/)
├── app/
├── components/          # KB management, agent config, monitoring
└── ...

mobile/                   # Native Mobile App
├── ios/
├── android/
├── src/
└── ...
```

## Interfaces Summary

| Interface | Location | Audience | Auth |
|-----------|----------|----------|------|
| User UI | frontend/ | Customers | Customer auth |
| Admin Panel | admin/ or frontend/app/admin/ | Admins | Admin role, RBAC |
| Mobile App | mobile/ | Customers / agents | Same auth as web; push tokens |

- **Clean architecture:** Routes → Services → Repositories
- **Unified conversation:** One thread per customer interaction across channels
- **Modular integrations:** Adapter pattern for Twilio, CRM, etc.
- **OpenAI abstraction:** Wrap in service layer for swaps/testing
- **Supabase as source of truth:** Postgres + pgvector; Redis for ephemeral state
