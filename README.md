
# TE AI Customer Support Pro

A serious end-to-end prototype for a telecommunications AI customer-support platform.

## Implemented features

### 1. RAG knowledge base
A local knowledge base with retrieval for troubleshooting and escalation guidance. The retrieval layer is deliberately isolated so it can later be replaced with a vector database such as pgvector.

### 2. Multilingual AI
The classifier handles Arabic, English and common Franco-Arabic patterns using normalization plus word/character TF-IDF. The architecture is ready for a transformer embedding/classification model.

### 3. Conversation memory
Conversation messages are persisted by session ID in the database.

### 4. Customer information extraction
Basic phone-number extraction is included. Production deployment should connect to an authorized CRM/account-verification system rather than trusting chat-provided identity.

### 5. Human escalation
Low-confidence, critical and explicit human-agent requests are routed to escalation.

### 6. Ticket lifecycle
Tickets support:
Open → In Progress → Escalated → Resolved → Closed

Tickets also have priority, SLA due time, assignment, resolution and audit logs.

### 7. Model monitoring foundation
Every prediction stores confidence; analytics exposes average confidence and ticket outcomes. This can be extended with drift and per-category performance monitoring.

### 8. Authentication and roles
JWT authentication and roles:
- customer
- agent
- supervisor
- admin

### 9. PostgreSQL-ready architecture
SQLAlchemy abstracts the database. SQLite works locally; PostgreSQL is provided in Docker Compose.

### 10. FastAPI backend
Endpoints include:
- GET `/health`
- POST `/auth/token`
- POST `/auth/register`
- POST `/chat`
- POST `/tickets`
- GET `/tickets`
- PATCH `/tickets/{ticket_id}`
- GET `/analytics`

Swagger docs are available at `/docs` when the API is running.

### 11. Dashboard
Streamlit dashboard includes:
- Ticket KPIs
- Resolution rate
- Escalation count
- Category analytics
- Priority analytics
- Ticket explorer
- CSV export

### 12. Mock data
30,000 complaint records are included with:
`ticket_id, ticket_text, category, channel, status, priority, customer_satisfaction, resolution_minutes`

## Run locally

Create a virtual environment:

Windows:
```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install:
```bash
pip install -r requirements.txt
```

Train:
```bash
python scripts/train_model.py
```

Run API:
```bash
uvicorn backend.app.main:app --reload
```

Run dashboard in another terminal:
```bash
streamlit run frontend/app.py
```

Default demo admin:
```text
username: admin
password: Admin123!
```

**Change this password and JWT secret before any real deployment.**

## Production architecture

Customer
→ Web/Mobile UI
→ API Gateway
→ Authentication
→ Conversation Orchestrator
→ Intent/Complaint Model
→ RAG Knowledge Layer
→ Customer/CRM tools
→ Ticketing/Agent Escalation
→ Guardrails
→ Response

Operational events
→ Database/Event Layer
→ Analytics
→ Monitoring
→ Supervisor Dashboard

## Real TE integration

The project intentionally does not claim access to real TE customer accounts, billing, network, CRM, or internal systems. Those must be integrated through authorized APIs.

For the real internship deployment, replace:
- local ticket storage → official ticket/CRM API
- local KB → approved TE knowledge base
- mock complaint CSV → approved 300,000-row dataset
- demo authentication → company identity provider
- phone extraction → verified customer/account lookup
- local analytics → approved enterprise BI/data platform

## Security checklist before production

- Change demo credentials
- Use a strong secret manager for JWT keys
- HTTPS everywhere
- Encrypt sensitive data
- Mask PII in logs
- Add rate limiting
- Add API gateway/WAF
- Add role-based permissions per endpoint
- Add audit retention policy
- Add prompt/input validation
- Add human approval for sensitive actions
- Never expose internal customer/account data to the model without authorization
- Run security and load tests

## Transformer upgrade

The current classifier is intentionally lightweight and easy to run locally. For the next model version, benchmark a multilingual transformer such as a multilingual MiniLM/XLM-R family model against the current classifier, using a held-out test set and per-category F1 rather than accuracy alone. Do not replace the baseline until the new model is demonstrably better.
