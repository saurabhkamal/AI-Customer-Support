# Database Schema: AI Customer Support Copilot

**Database:** Supabase (PostgreSQL + pgvector extension)

---

## Core Entities

### organizations
Multi-tenant isolation.

| Column       | Type         | Notes                    |
|-------------|--------------|--------------------------|
| id          | uuid, PK     |                          |
| name        | varchar(255) |                          |
| settings    | jsonb        | Tenant config            |
| created_at  | timestamptz  |                          |
| updated_at  | timestamptz  |                          |

---

### customers
Customer identity for context and history.

| Column       | Type         | Notes                    |
|-------------|--------------|--------------------------|
| id          | uuid, PK     |                          |
| organization_id | uuid, FK  |                          |
| external_id | varchar(255) | CRM/WhatsApp phone, etc. |
| email       | varchar(255) |                          |
| name        | varchar(255) |                          |
| metadata    | jsonb        | Purchase history, etc.   |
| created_at  | timestamptz  |                          |
| updated_at  | timestamptz  |                          |

---

### conversations
Unified thread across channels.

| Column         | Type         | Notes                       |
|----------------|--------------|-----------------------------|
| id             | uuid, PK     |                             |
| organization_id| uuid, FK     |                             |
| customer_id    | uuid, FK     |                             |
| channel        | varchar(50)  | web, whatsapp, sms, email, slack, voice, video |
| external_id    | varchar(255) | Twilio SID, etc.            |
| status         | varchar(50)  | open, active, resolved, closed |
| metadata       | jsonb        | Channel-specific data       |
| created_at     | timestamptz  |                             |
| updated_at     | timestamptz  |                             |

**Indexes:** organization_id, customer_id, channel, status, external_id

---

### messages
Messages within a conversation.

| Column          | Type         | Notes                    |
|-----------------|--------------|--------------------------|
| id              | uuid, PK     |                          |
| conversation_id | uuid, FK     |                          |
| role            | varchar(20)  | user, assistant, agent   |
| content         | text         |                          |
| external_id     | varchar(255) | Twilio MessageSid, etc.  |
| metadata        | jsonb        | Attachments, NLP tags    |
| created_at      | timestamptz  |                          |

**Indexes:** conversation_id, created_at

---

### tickets
Support tickets linked to conversations.

| Column          | Type         | Notes                    |
|-----------------|--------------|--------------------------|
| id              | uuid, PK     |                          |
| organization_id | uuid, FK     |                          |
| conversation_id | uuid, FK     |                          |
| customer_id     | uuid, FK     |                          |
| assignee_id     | uuid, FK     | agent                    |
| subject         | varchar(500) |                          |
| status          | varchar(50)  | open, in_progress, resolved, closed |
| priority        | varchar(20)  | low, medium, high, urgent |
| category        | varchar(100) |                          |
| sla_due_at      | timestamptz  |                          |
| summary         | text         | AI-generated             |
| metadata        | jsonb        | NLP, routing, etc.       |
| created_at      | timestamptz  |                          |
| updated_at      | timestamptz  |                          |
| resolved_at     | timestamptz  |                          |

**Indexes:** organization_id, assignee_id, status, priority, sla_due_at

---

### agents
Support agents and admins. Roles: `agent`, `admin`, `supervisor`.

| Column          | Type         | Notes                    |
|-----------------|--------------|--------------------------|
| id              | uuid, PK     |                          |
| organization_id | uuid, FK     |                          |
| email           | varchar(255) |                          |
| name            | varchar(255) |                          |
| role            | varchar(50)  | agent, admin, supervisor |
| settings        | jsonb        |                          |
| created_at      | timestamptz  |                          |
| updated_at      | timestamptz  |                          |

---

### knowledge_documents
Ingested documents for RAG.

| Column          | Type         | Notes                    |
|-----------------|--------------|--------------------------|
| id              | uuid, PK     |                          |
| organization_id | uuid, FK     |                          |
| title           | varchar(500) |                          |
| source_type     | varchar(50)  | pdf, url, text, faq      |
| source_url      | text         |                          |
| status          | varchar(50)  | pending, processed, failed |
| version         | int          | Version control          |
| metadata        | jsonb        |                          |
| created_at      | timestamptz  |                          |
| updated_at      | timestamptz  |                          |

---

### knowledge_chunks
Chunked content with embeddings (pgvector).

| Column          | Type         | Notes                    |
|-----------------|--------------|--------------------------|
| id              | uuid, PK     |                          |
| document_id     | uuid, FK     |                          |
| content         | text         |                          |
| embedding       | vector(1536) | OpenAI embedding dim     |
| chunk_index     | int          | Order in document        |
| metadata        | jsonb        | page, section, etc.      |
| created_at      | timestamptz  |                          |

**Index:** HNSW or IVFFlat on embedding for similarity search.

---

### calls
Voice/video call metadata.

| Column          | Type         | Notes                    |
|-----------------|--------------|--------------------------|
| id              | uuid, PK     |                          |
| conversation_id | uuid, FK     |                          |
| type            | varchar(20)  | voice, video             |
| recording_url   | text         | S3/Supabase Storage      |
| transcript      | text         |                          |
| summary         | text         | AI-generated             |
| duration_sec    | int          |                          |
| metadata        | jsonb        |                          |
| created_at      | timestamptz  |                          |

---

### audit_logs
Compliance and traceability.

| Column       | Type         | Notes                    |
|-------------|--------------|--------------------------|
| id          | uuid, PK     |                          |
| organization_id | uuid, FK  |                          |
| actor_id    | uuid         | User/agent/system        |
| action      | varchar(100) |                          |
| resource    | varchar(100) |                          |
| resource_id | uuid         |                          |
| details     | jsonb        |                          |
| ip_address  | inet         |                          |
| created_at  | timestamptz  |                          |

**Indexes:** organization_id, actor_id, resource, created_at

---

### integrations
External system configuration.

| Column          | Type         | Notes                    |
|-----------------|--------------|--------------------------|
| id              | uuid, PK     |                          |
| organization_id | uuid, FK     |                          |
| type            | varchar(50)  | twilio, salesforce, zendesk, slack |
| config          | jsonb        | Encrypted credentials    |
| enabled         | boolean      |                          |
| created_at      | timestamptz  |                          |
| updated_at      | timestamptz  |                          |

---

## Interface Access

- **User UI:** Customers use `customers`; agents use `agents` with role `agent`
- **Admin Panel:** `agents` with role `admin` or `supervisor`
- **Mobile App:** Same as User UI; may store push tokens in `customers` or `agents.metadata`

---

## Extensions

- `pgvector` for embedding similarity search
- Use Supabase RLS (Row Level Security) for multi-tenant isolation
