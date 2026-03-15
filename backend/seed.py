"""
Seed script — Neo Bank AI Customer Support
Creates all test data under ONE shared tenant.

Run from backend/ directory:
    python seed.py
"""
import asyncio
import uuid
from datetime import datetime, timezone, timedelta

from app.core.config import settings
from app.core.security import hash_password, create_access_token, create_refresh_token
from app.integrations.supabase_client import get_supabase

NOW = datetime.now(timezone.utc)

def ts(offset_hours: int = 0) -> str:
    return (NOW - timedelta(hours=offset_hours)).isoformat()

def new_id() -> str:
    return str(uuid.uuid4())


def seed():
    db = get_supabase()

    # -------------------------------------------------------------------------
    # 1. TENANT
    # -------------------------------------------------------------------------
    tenant_id = new_id()
    db.table("tenants").insert({
        "id": tenant_id,
        "name": "Neo Bank",
        "settings": {},
        "created_at": ts(),
        "updated_at": ts(),
    }).execute()
    print(f"[OK] Tenant created: {tenant_id}")

    # -------------------------------------------------------------------------
    # 2. USERS
    # -------------------------------------------------------------------------
    admin_id    = new_id()
    agent1_id   = new_id()
    agent2_id   = new_id()
    customer1_id = new_id()
    customer2_id = new_id()

    users = [
        {"id": admin_id,    "email": "admin@neobank.com",    "name": "Neo Bank Admin",  "role": "admin",    "password_hash": hash_password("Admin@123")},
        {"id": agent1_id,   "email": "sarah@neobank.com",    "name": "Sarah Mitchell",  "role": "agent",    "password_hash": hash_password("Agent@123")},
        {"id": agent2_id,   "email": "james@neobank.com",    "name": "James Carter",    "role": "agent",    "password_hash": hash_password("Agent@123")},
        {"id": customer1_id,"email": "alice@example.com",    "name": "Alice Johnson",   "role": "customer", "password_hash": hash_password("Customer@123")},
        {"id": customer2_id,"email": "bob@example.com",      "name": "Bob Smith",       "role": "customer", "password_hash": hash_password("Customer@123")},
    ]

    for u in users:
        db.table("users").insert({
            **u,
            "tenant_id": tenant_id,
            "created_at": ts(),
            "updated_at": ts(),
        }).execute()

    print(f"[OK] {len(users)} users created")

    # -------------------------------------------------------------------------
    # 3. AGENTS (agent + admin get agent records)
    # -------------------------------------------------------------------------
    agent_record_admin = new_id()
    agent_record_s     = new_id()
    agent_record_j     = new_id()

    agents = [
        {"id": agent_record_admin, "user_id": admin_id,  "email": "admin@neobank.com", "name": "Neo Bank Admin", "status": "available", "active_tickets": 1, "skills": ["billing", "admin"]},
        {"id": agent_record_s,     "user_id": agent1_id, "email": "sarah@neobank.com", "name": "Sarah Mitchell", "status": "available", "active_tickets": 2, "skills": ["technical", "billing"]},
        {"id": agent_record_j,     "user_id": agent2_id, "email": "james@neobank.com", "name": "James Carter",   "status": "busy",      "active_tickets": 3, "skills": ["general", "onboarding"]},
    ]

    for a in agents:
        db.table("agents").insert({
            **a,
            "tenant_id": tenant_id,
            "created_at": ts(),
            "updated_at": ts(),
        }).execute()

    print(f"[OK] {len(agents)} agent records created")

    # -------------------------------------------------------------------------
    # 4. CUSTOMERS
    # -------------------------------------------------------------------------
    cust_record1 = new_id()
    cust_record2 = new_id()

    for cid, uid, email, name in [
        (cust_record1, customer1_id, "alice@example.com", "Alice Johnson"),
        (cust_record2, customer2_id, "bob@example.com",   "Bob Smith"),
    ]:
        db.table("customers").insert({
            "id": cid, "user_id": uid, "email": email, "name": name,
            "tenant_id": tenant_id, "metadata": {},
            "created_at": ts(), "updated_at": ts(),
        }).execute()

    print("[OK] 2 customer records created")

    # -------------------------------------------------------------------------
    # 5. CONVERSATIONS
    # -------------------------------------------------------------------------
    conv1_id = new_id()
    conv2_id = new_id()
    conv3_id = new_id()

    conversations = [
        {"id": conv1_id, "customer_id": cust_record1, "channel": "web",   "status": "active"},
        {"id": conv2_id, "customer_id": cust_record2, "channel": "web",   "status": "open"},
        {"id": conv3_id, "customer_id": cust_record1, "channel": "web",   "status": "resolved"},
    ]

    for c in conversations:
        db.table("conversations").insert({
            **c,
            "tenant_id": tenant_id, "metadata": {},
            "created_at": ts(2), "updated_at": ts(),
        }).execute()

    print(f"[OK] {len(conversations)} conversations created")

    # -------------------------------------------------------------------------
    # 6. MESSAGES
    # -------------------------------------------------------------------------
    messages = [
        # Conv 1 — Alice asking about card block
        {"id": new_id(), "conversation_id": conv1_id, "role": "user",      "content": "Hi, my debit card was blocked suddenly. Can you help?",              "citations": []},
        {"id": new_id(), "conversation_id": conv1_id, "role": "assistant",  "content": "I'm sorry to hear that Alice. Card blocks can occur due to suspicious activity detection or failed PIN attempts. Let me check your account status.", "citations": []},
        {"id": new_id(), "conversation_id": conv1_id, "role": "user",      "content": "I did try the wrong PIN a few times. How do I unblock it?",           "citations": []},
        {"id": new_id(), "conversation_id": conv1_id, "role": "assistant",  "content": "You can unblock your card by visiting the nearest branch with a valid ID, or by calling our 24/7 helpline at 1800-NEO-BANK. The card will be active within 30 minutes.", "citations": []},
        # Conv 2 — Bob asking about loan
        {"id": new_id(), "conversation_id": conv2_id, "role": "user",      "content": "What are the interest rates for a personal loan?",                    "citations": []},
        {"id": new_id(), "conversation_id": conv2_id, "role": "assistant",  "content": "Neo Bank personal loans start at 10.5% p.a. for amounts up to ₹5 lakhs, with flexible tenures of 12–60 months. Would you like to know the eligibility criteria?", "citations": []},
    ]

    for m in messages:
        db.table("messages").insert({
            **m,
            "metadata": {}, "created_at": ts(1),
        }).execute()

    print(f"[OK] {len(messages)} messages created")

    # -------------------------------------------------------------------------
    # 7. TICKETS
    # -------------------------------------------------------------------------
    ticket1_id = new_id()
    ticket2_id = new_id()
    ticket3_id = new_id()
    ticket4_id = new_id()
    ticket5_id = new_id()

    tickets = [
        {"id": ticket1_id, "subject": "Debit card blocked without reason",           "status": "open",        "priority": "high",   "customer_id": cust_record1, "assigned_agent_id": agent_record_s, "conversation_id": conv1_id},
        {"id": ticket2_id, "subject": "Personal loan interest rate clarification",    "status": "in_progress", "priority": "medium", "customer_id": cust_record2, "assigned_agent_id": agent_record_j, "conversation_id": conv2_id},
        {"id": ticket3_id, "subject": "UPI transaction failed but amount deducted",   "status": "open",        "priority": "urgent", "customer_id": cust_record1, "assigned_agent_id": agent_record_s, "conversation_id": None},
        {"id": ticket4_id, "subject": "Unable to update KYC documents online",        "status": "resolved",    "priority": "low",    "customer_id": cust_record2, "assigned_agent_id": agent_record_j, "conversation_id": None},
        {"id": ticket5_id, "subject": "Request for bank statement for last 6 months", "status": "closed",      "priority": "low",    "customer_id": cust_record1, "assigned_agent_id": agent_record_admin, "conversation_id": None},
    ]

    for t in tickets:
        db.table("tickets").insert({
            **t,
            "tenant_id": tenant_id, "metadata": {},
            "created_at": ts(5), "updated_at": ts(),
            "closed_at": ts() if t["status"] == "closed" else None,
        }).execute()

    print(f"[OK] {len(tickets)} tickets created")

    # -------------------------------------------------------------------------
    # 8. TICKET MESSAGES
    # -------------------------------------------------------------------------
    ticket_messages = [
        {"ticket_id": ticket1_id, "role": "user",  "content": "My debit card was suddenly blocked. I have an urgent payment pending."},
        {"ticket_id": ticket1_id, "role": "agent", "content": "Hello Alice, I can see the block was triggered by 3 failed PIN attempts. I'm escalating this to our card team for immediate resolution."},
        {"ticket_id": ticket2_id, "role": "user",  "content": "I need a personal loan of ₹2 lakhs. What are the current rates?"},
        {"ticket_id": ticket2_id, "role": "agent", "content": "Hi Bob, for ₹2 lakhs the rate would be 11.5% p.a. with a processing fee of 1.5%. Would you like to proceed with an application?"},
        {"ticket_id": ticket3_id, "role": "user",  "content": "I paid ₹4,500 via UPI but the transaction shows failed and the money is gone from my account."},
    ]

    for tm in ticket_messages:
        db.table("ticket_messages").insert({
            "id": new_id(), **tm,
            "metadata": {}, "created_at": ts(3),
        }).execute()

    print(f"[OK] {len(ticket_messages)} ticket messages created")

    # -------------------------------------------------------------------------
    # 9. KNOWLEDGE COLLECTION + DOCUMENTS
    # -------------------------------------------------------------------------
    kb_collection_id = new_id()
    db.table("knowledge_collections").insert({
        "id": kb_collection_id, "name": "Neo Bank Help Center",
        "description": "Official product FAQs, policy docs, and support guides",
        "tenant_id": tenant_id,
        "created_at": ts(), "updated_at": ts(),
    }).execute()

    kb_docs = [
        {"title": "Card Block & Unblock Policy",       "source_type": "text", "status": "ready"},
        {"title": "Personal Loan Eligibility Guide",   "source_type": "text", "status": "ready"},
        {"title": "UPI Transaction Dispute Process",   "source_type": "text", "status": "ready"},
        {"title": "KYC Document Update — User Guide",  "source_type": "text", "status": "ready"},
        {"title": "Bank Statement Request Procedure",  "source_type": "text", "status": "ready"},
    ]

    for doc in kb_docs:
        db.table("knowledge_documents").insert({
            "id": new_id(), **doc,
            "collection_id": kb_collection_id,
            "tenant_id": tenant_id, "metadata": {},
            "created_at": ts(), "updated_at": ts(),
        }).execute()

    print(f"[OK] 1 KB collection + {len(kb_docs)} documents created")

    # -------------------------------------------------------------------------
    # PRINT CREDENTIALS
    # -------------------------------------------------------------------------
    print("\n" + "="*60)
    print("  SEED COMPLETE — LOGIN CREDENTIALS")
    print("="*60)
    print(f"\n  URL : http://localhost:3000/login")
    print(f"\n  {'Role':<12} {'Email':<30} {'Password'}")
    print(f"  {'-'*55}")
    print(f"  {'Admin':<12} {'admin@neobank.com':<30} Admin@123")
    print(f"  {'Agent':<12} {'sarah@neobank.com':<30} Agent@123")
    print(f"  {'Agent':<12} {'james@neobank.com':<30} Agent@123")
    print(f"  {'Customer':<12} {'alice@example.com':<30} Customer@123")
    print(f"  {'Customer':<12} {'bob@example.com':<30} Customer@123")
    print(f"\n  Tenant ID : {tenant_id}")
    print("="*60 + "\n")


if __name__ == "__main__":
    seed()
