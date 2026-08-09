
# Architecture

## Core AI loop

1. Receive customer message.
2. Normalize Arabic/English/Arabizi text.
3. Mask PII for model-safe processing.
4. Classify complaint.
5. Calculate confidence.
6. Retrieve approved support knowledge.
7. Apply guardrails.
8. Respond or route to human.
9. Optionally create ticket.
10. Persist ticket and audit event.
11. Surface metrics on dashboard.

## Model strategy

The demo uses a transparent classical baseline:
- word TF-IDF n-grams
- character n-grams
- Logistic Regression

This is intentional: it is fast, explainable, CPU-friendly and strong for a prototype.

For production semantic understanding, the next model can be a multilingual transformer fine-tuned on TE-labeled complaints, with a separate embedding/RAG layer.

## Database migration

The services isolate ticket storage behind functions. Replacing CSV with PostgreSQL can therefore be done without changing the UI/orchestrator contract.
