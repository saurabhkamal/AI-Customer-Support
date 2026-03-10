# API Specification: AI Customer Support Copilot

## Base URL

- Production: `https://api.<domain>/api/v1`
- Version prefix: `/api/v1`

## Authentication

- **API Keys:** `Authorization: Bearer <api_key>` for programmatic access
- **Session/JWT:** For User UI (web), Admin Panel, and Mobile App
- **Role-based access:** Admin-only, agent-only, and user-scoped endpoints
- **Webhook signatures:** Twilio, Slack, etc., validated per provider

## Interface Clients

| Interface | Base | Notes |
|-----------|------|-------|
| User UI (Web) | Next.js | Chat, tickets, video |
| Admin Panel | Next.js | /admin routes; admin role required |
| Mobile App (Native) | iOS/Android | Same API; pagination, lightweight payloads; push for notifications |

---

## Chat API

### POST /chat/messages
Send a chat message and receive AI or agent response.

**Request:**
```json
{
  "conversation_id": "uuid",
  "content": "string",
  "channel": "web|whatsapp|sms|email|slack",
  "metadata": {}
}
```

**Response:**
```json
{
  "message_id": "uuid",
  "content": "string",
  "role": "assistant|user|agent",
  "created_at": "ISO8601"
}
```

### GET /chat/conversations/:id
Get conversation history with messages.

### GET /chat/conversations/:id/stream
WebSocket or SSE stream for real-time AI responses.

---

## Ticket API

### POST /tickets
Create ticket (or auto-created from conversation).

**Request:**
```json
{
  "conversation_id": "uuid",
  "subject": "string",
  "priority": "low|medium|high|urgent",
  "category": "string"
}
```

### GET /tickets
List tickets with filters (status, priority, assignee, date range).

### GET /tickets/:id
Get ticket details, messages, summary.

### PATCH /tickets/:id
Update ticket (status, assignee, priority).

### POST /tickets/:id/summarize
Generate AI ticket summary.

---

## Voice API

### POST /voice/transcribe
Speech-to-text (Whisper).

**Request:** `multipart/form-data` with `audio` file.

**Response:**
```json
{
  "text": "string",
  "language": "string",
  "duration_seconds": 0
}
```

### POST /voice/synthesize
Text-to-speech.

**Request:**
```json
{
  "text": "string",
  "voice": "alloy|echo|fable|onyx|nova|shimmer"
}
```

**Response:** Audio binary (e.g., MP3) or streaming.

### POST /voice/calls/:id/summarize
Summarize call transcript.

---

## Agent Copilot API

### POST /copilot/suggest-reply
Get suggested reply for current conversation.

**Request:**
```json
{
  "conversation_id": "uuid",
  "context": "string"
}
```

**Response:**
```json
{
  "suggestions": ["string"],
  "sources": []
}
```

### POST /copilot/summarize-ticket
Generate ticket summary.

### GET /copilot/knowledge
Retrieve relevant knowledge base chunks for context.

---

## Webhooks (Inbound)

### POST /webhooks/twilio/whatsapp
Twilio WhatsApp inbound messages.

### POST /webhooks/twilio/sms
Twilio SMS inbound messages.

### POST /webhooks/twilio/email
Twilio Email inbound (if applicable).

### POST /webhooks/slack
Slack events (optional).

**All webhooks:** Validate provider signature; return 200 quickly; process async.

---

## Knowledge Base API

### POST /knowledge/ingest
Ingest documents (PDF, text, URL).

**Request:** `multipart/form-data` or JSON with `source_url`, `content`.

### GET /knowledge/search
Semantic search over knowledge base.

**Query:** `?q=...&top_k=5&filters=...`

### GET /knowledge/documents
List ingested documents.

---

## Admin API

Admin-only endpoints (require admin role):

- `GET/POST/PATCH/DELETE /admin/agents` — Agent management
- `GET/POST/PATCH/DELETE /admin/knowledge/*` — Knowledge base CRUD
- `GET /admin/config` — AI model config
- `GET /admin/monitoring` — System monitoring, usage analytics
- `GET/POST/DELETE /admin/api-keys` — API key management

---

## Developer / Support API

### Support API
- Create/list/update support tickets
- Attach to conversations

### Chat API
- Send/receive messages
- Create conversations

### Voice API
- Transcribe, synthesize
- Call metadata

### Webhooks
- Outbound webhooks for ticket events, message events
- Configurable per tenant

---

## Response Format

**Success:**
```json
{
  "data": {},
  "meta": { "page": 1, "limit": 20, "total": 100 }
}
```

**Error:**
```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": {}
  }
}
```

**Status codes:** 200, 201, 400, 401, 403, 404, 422, 429, 500.

---

## Rate Limits

- Public APIs: configurable per key (e.g., 100 req/min)
- Webhook endpoints: validate provider rate limits
- OpenAI: respect model rate limits; implement backoff
