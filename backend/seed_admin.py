"""
Seeds all test data under the existing admin tenant (k.s13114@gmail.com).
Reassigns any existing seeded users to this tenant rather than duplicating.
Run: python seed_admin.py
"""
import uuid
from datetime import datetime, timezone, timedelta
from app.integrations.supabase_client import get_supabase

db = get_supabase()
TENANT_ID     = "ed57345e-5be5-4e7b-a431-c962f2618708"
ADMIN_USER_ID = "18f360e5-ea4d-4dff-9966-cf16f8f8c493"
NOW = datetime.now(timezone.utc)

def nid(): return str(uuid.uuid4())
def ts(h=0): return (NOW - timedelta(hours=h)).isoformat()

# ── 1. Reassign all existing seeded users to admin tenant ──────────────────
for email in ["sarah@neobank.com", "james@neobank.com", "alice@example.com", "bob@example.com"]:
    db.table("users").update({"tenant_id": TENANT_ID}).eq("email", email).execute()
print("Reassigned existing users to admin tenant")

# ── 2. Reassign existing agent records ────────────────────────────────────
for email in ["sarah@neobank.com", "james@neobank.com"]:
    db.table("agents").update({"tenant_id": TENANT_ID}).eq("email", email).execute()
print("Reassigned existing agent records")

# ── 3. Reassign existing customer records ─────────────────────────────────
for email in ["alice@example.com", "bob@example.com"]:
    db.table("customers").update({"tenant_id": TENANT_ID}).eq("email", email).execute()
print("Reassigned existing customer records")

# ── 4. Ensure admin has an agent record ───────────────────────────────────
existing_admin_agent = db.table("agents").select("id").eq("user_id", ADMIN_USER_ID).execute()
if not existing_admin_agent.data:
    db.table("agents").insert({
        "id": nid(), "user_id": ADMIN_USER_ID,
        "email": "k.s13114@gmail.com", "name": "Neo Bank Admin",
        "status": "available", "active_tickets": 1,
        "skills": ["admin", "billing"],
        "tenant_id": TENANT_ID, "created_at": ts(), "updated_at": ts(),
    }).execute()
    print("Admin agent record created")
else:
    db.table("agents").update({"tenant_id": TENANT_ID}).eq("user_id", ADMIN_USER_ID).execute()
    print("Admin agent record updated to correct tenant")

# ── Fetch IDs we'll need ───────────────────────────────────────────────────
def get_user(email):
    return db.table("users").select("id").eq("email", email).single().execute().data

def get_agent(email):
    return db.table("agents").select("id").eq("email", email).single().execute().data

def get_customer(email):
    return db.table("customers").select("id").eq("email", email).single().execute().data

agent1_aid    = get_agent("sarah@neobank.com")["id"]
agent2_aid    = get_agent("james@neobank.com")["id"]
admin_agent_id = get_agent("k.s13114@gmail.com")["id"]
c1id          = get_customer("alice@example.com")["id"]
c2id          = get_customer("bob@example.com")["id"]

# ── 5. Clear any old cross-tenant conversations/tickets ───────────────────
db.table("ticket_messages").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
db.table("messages").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
db.table("tickets").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
db.table("conversations").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
db.table("knowledge_documents").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
db.table("knowledge_collections").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
print("Cleared old conversations / tickets / KB")

# ── 6. Conversations ──────────────────────────────────────────────────────
conv1 = nid(); conv2 = nid(); conv3 = nid()
db.table("conversations").insert({"id": conv1, "customer_id": c1id, "channel": "web",
    "status": "active", "tenant_id": TENANT_ID, "metadata": {}, "created_at": ts(2), "updated_at": ts()}).execute()
db.table("conversations").insert({"id": conv2, "customer_id": c2id, "channel": "web",
    "status": "open", "tenant_id": TENANT_ID, "metadata": {}, "created_at": ts(3), "updated_at": ts()}).execute()
db.table("conversations").insert({"id": conv3, "customer_id": c1id, "channel": "web",
    "status": "resolved", "tenant_id": TENANT_ID, "metadata": {}, "created_at": ts(5), "updated_at": ts()}).execute()
print("3 conversations created")

# ── 7. Messages ───────────────────────────────────────────────────────────
for cid, role, content in [
    (conv1, "user",      "Hi, my debit card was blocked suddenly. Can you help?"),
    (conv1, "assistant", "Hello Alice! Card blocks occur due to failed PIN attempts. Let me check your account."),
    (conv1, "user",      "I tried the wrong PIN twice. How do I unblock it?"),
    (conv1, "assistant", "Unblock via nearest branch with ID, or call 1800-NEO-BANK. Active within 30 minutes."),
    (conv2, "user",      "What are the interest rates for a personal loan?"),
    (conv2, "assistant", "Personal loans start at 10.5% p.a. for up to Rs 5 lakhs, tenure 12-60 months."),
]:
    db.table("messages").insert({"id": nid(), "conversation_id": cid, "role": role,
        "content": content, "citations": [], "metadata": {}, "created_at": ts(1)}).execute()
print("6 messages created")

# ── 8. Tickets ────────────────────────────────────────────────────────────
t1=nid(); t2=nid(); t3=nid(); t4=nid(); t5=nid()
for tid, subj, status, prio, cust, agent, conv in [
    (t1, "Debit card blocked without reason",          "open",        "high",   c1id, agent1_aid,    conv1),
    (t2, "Personal loan interest rate clarification",   "in_progress", "medium", c2id, agent2_aid,    conv2),
    (t3, "UPI transaction failed but amount deducted",  "open",        "urgent", c1id, agent1_aid,    None),
    (t4, "Unable to update KYC documents online",       "resolved",    "low",    c2id, agent2_aid,    None),
    (t5, "Request for bank statement last 6 months",    "closed",      "low",    c1id, admin_agent_id, None),
]:
    db.table("tickets").insert({"id": tid, "subject": subj, "status": status, "priority": prio,
        "customer_id": cust, "assigned_agent_id": agent, "conversation_id": conv,
        "tenant_id": TENANT_ID, "metadata": {}, "created_at": ts(5), "updated_at": ts(),
        "closed_at": ts() if status == "closed" else None}).execute()
print("5 tickets created")

# ── 9. Ticket messages ────────────────────────────────────────────────────
for tid, role, content in [
    (t1, "user",  "My debit card was blocked. I have an urgent payment pending."),
    (t1, "agent", "Hi Alice, block triggered by 3 failed PIN attempts. Escalating to card team now."),
    (t2, "user",  "I need a personal loan of Rs 2 lakhs. What are the current rates?"),
    (t2, "agent", "Hi Bob, rate is 11.5% p.a. with 1.5% processing fee. Want to apply?"),
    (t3, "user",  "I paid Rs 4500 via UPI but it shows failed and money was debited!"),
]:
    db.table("ticket_messages").insert({"id": nid(), "ticket_id": tid, "role": role,
        "content": content, "metadata": {}, "created_at": ts(3)}).execute()
print("5 ticket messages created")

# ── 10. Knowledge Base ────────────────────────────────────────────────────
kbcol = nid()
db.table("knowledge_collections").insert({"id": kbcol, "name": "Neo Bank Help Center",
    "description": "FAQs, policy docs, and support guides",
    "tenant_id": TENANT_ID, "created_at": ts(), "updated_at": ts()}).execute()
for title in ["Card Block and Unblock Policy", "Personal Loan Eligibility Guide",
              "UPI Transaction Dispute Process", "KYC Document Update Guide",
              "Bank Statement Request Procedure"]:
    db.table("knowledge_documents").insert({"id": nid(), "title": title,
        "source_type": "text", "status": "ready", "collection_id": kbcol,
        "tenant_id": TENANT_ID, "metadata": {}, "created_at": ts(), "updated_at": ts()}).execute()
print("1 KB collection + 5 documents created")

print()
print("=" * 55)
print("  SEED COMPLETE — all data under your admin tenant")
print("=" * 55)
print("  Admin    : k.s13114@gmail.com   (your password)")
print("  Agent    : sarah@neobank.com    / Agent@123")
print("  Agent    : james@neobank.com    / Agent@123")
print("  Customer : alice@example.com    / Customer@123")
print("  Customer : bob@example.com      / Customer@123")
print("=" * 55)
