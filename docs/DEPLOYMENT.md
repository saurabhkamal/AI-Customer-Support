# Deployment: AI Customer Support Copilot

## Overview

- **Infrastructure:** AWS
- **Database:** Supabase (hosted PostgreSQL + pgvector)
- **Backend:** FastAPI (containerized)
- **User Interface:** Next.js (static/SSR or containerized)
- **Admin Panel:** Next.js (same app or separate; /admin)
- **Mobile App:** Native (React Native/Expo or Swift+Kotlin); App Store / Play Store
- **Messaging:** Twilio (SaaS)
- **AI:** OpenAI API (SaaS)

---

## AWS Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  Route 53 / CloudFront (optional)                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  ALB (Application Load Balancer)                                 │
│  - HTTPS termination                                             │
│  - Path routing: /api/* → backend, /* → user UI, /admin → admin   │
└─────────────────────────────────────────────────────────────────┘
         │                                    │
         ▼                                    ▼
┌──────────────────────┐            ┌──────────────────────┐
│  ECS Fargate         │            │  S3 + CloudFront     │
│  Backend (FastAPI)   │            │  User UI + Admin     │
│  - Auto-scaling      │            │  or ECS for SSR      │
│  - Task definitions  │            │                      │
└──────────────────────┘            └──────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│  ElastiCache (Redis) - Session, cache, queues                    │
└─────────────────────────────────────────────────────────────────┘

External (managed):
- Supabase: Database, Auth, Storage
- Twilio: WhatsApp, SMS, Email
- OpenAI: API
```

---

## Services

| Service   | Purpose                          |
|-----------|----------------------------------|
| ECS Fargate | FastAPI backend containers     |
| ALB        | Load balancing, HTTPS; route /api, /admin, / |
| ElastiCache | Redis for cache, queues        |
| S3         | Static frontend, call recordings |
| Supabase   | PostgreSQL, pgvector, Storage   |

---

## Environment Variables

**Backend:**
- `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`
- `REDIS_URL`
- `OPENAI_API_KEY`
- `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_WHATSAPP_NUMBER`, etc.
- `JWT_SECRET`, `API_KEY_HASH` (or use Supabase Auth)
- `ENVIRONMENT` (dev, staging, prod)
- `LOG_LEVEL`, `SENTRY_DSN` (optional)

**User UI / Admin Panel:**
- `NEXT_PUBLIC_API_URL`
- `NEXT_PUBLIC_WS_URL`
- `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY`

**Mobile App:**
- Same API base URL; push notification config (FCM, APNs)

---

## Docker

- **Backend:** Multi-stage Dockerfile; Python 3.11+; non-root user
- **Frontend:** Node 20+; `next build`; static export or Node server
- No secrets in images; inject via env/secrets manager

---

## CI/CD (Recommendations)

- **Build:** Run lint, tests, build on every PR
- **Deploy:**
  - Push image to ECR
  - Update ECS task definition
  - Blue-green or rolling deployment
- **Environments:** dev, staging, prod
- **Secrets:** AWS Secrets Manager or Parameter Store

---

## Supabase

- Use Supabase project for:
  - PostgreSQL + pgvector
  - Row Level Security for multi-tenant
  - Storage for file uploads, call recordings
  - Auth (optional) for agents
- Connect from AWS via Supabase connection string (private if available)

---

## Twilio

- Webhooks must be publicly reachable (ALB/domain)
- Use HTTPS; validate webhook signatures
- Configure WhatsApp sandbox or production number
- Configure email (Twilio SendGrid/Email API)

---

## Observability

- **Logs:** CloudWatch Logs; structured JSON
- **Metrics:** CloudWatch metrics; custom metrics for latency, errors
- **APM:** Optional (e.g., Sentry, Datadog)
- **Alarms:** High error rate, latency, Redis memory

---

## Security

- VPC: Private subnets for ECS; NAT for outbound
- IAM: Least privilege for ECS task role
- Secrets: Never in code; use Secrets Manager/Parameter Store
- WAF: Optional on ALB for DDoS and common attacks
