
import re, uuid
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from ..models.entities import Conversation, Ticket, AuditLog
from .classifier import predict
from .rag import retriever
from ..config import CONFIDENCE_THRESHOLD

FAQ = {
"Internet / Home Broadband":"Please restart the router, check the Internet/DSL indicator, and wait two minutes. If the issue continues, I can open a technical ticket.",
"Mobile Internet":"Please check that mobile data is enabled, airplane mode is off, and your bundle is active. If it still fails, I can open a support ticket.",
"Billing / Payment":"I can register a billing investigation. Please keep the transaction/reference number if you have one. Do not share passwords or full card details.",
"Recharge":"If you were charged but the recharge did not arrive, keep the transaction reference and I can register a recharge complaint.",
"SIM / Line":"I can help with SIM/line problems. Replacement or blocked-line cases may require authorized account verification.",
"Technical Support":"I can guide you through basic troubleshooting and open a technical ticket if the issue remains unresolved.",
"Complaint / Service Quality":"I'm sorry the issue was not resolved. I can register a formal complaint and route it for human follow-up."
}

def extract_customer_info(text):
    phone = re.search(r"(?:\+20|0)?1[0125]\d{8}", text.replace(" ",""))
    return {"phone": phone.group(0) if phone else ""}

def priority(text, confidence):
    t=text.lower()
    if any(k in t for k in ["urgent","critical","emergency","عاجل","فورا","ضروري"]): return "Critical"
    if confidence < CONFIDENCE_THRESHOLD: return "High"
    return "Medium"

def should_escalate(text, confidence):
    t=text.lower()
    return confidence < CONFIDENCE_THRESHOLD or any(
        k in t for k in ["human","agent","manager","supervisor","انسان","موظف","مدير","شكوى"]
    )

def chat(db:Session, session_id:str, message:str):
    db.add(Conversation(session_id=session_id, role="user", message=message))
    category,confidence,probs=predict(message)
    docs=retriever.search(message,3)
    escalate=should_escalate(message,confidence)
    p=priority(message,confidence)
    answer=FAQ[category]
    if docs:
        answer += f"\n\nKnowledge-base guidance: {docs[0]['content']}"
    if escalate:
        answer += "\n\nI recommend human-agent follow-up for this case."
    db.add(Conversation(session_id=session_id, role="assistant", message=answer))
    db.commit()
    return {
        "session_id":session_id,"category":category,"confidence":confidence,
        "priority":p,"escalate":escalate,"response":answer,
        "knowledge_sources":[{"id":d["id"],"title":d["title"],"score":d["score"]} for d in docs],
        "customer_info":extract_customer_info(message),
        "probabilities":probs
    }

def create_ticket(db, result, message, customer_name="", customer_phone=""):
    tid="TE-"+uuid.uuid4().hex[:10].upper()
    sla_hours={"Critical":2,"High":8,"Medium":24,"Low":72}[result["priority"]]
    now=datetime.utcnow()
    t=Ticket(ticket_id=tid, created_at=now, updated_at=now,
             customer_name=customer_name, customer_phone=customer_phone or result["customer_info"]["phone"],
             message=message, category=result["category"], confidence=result["confidence"],
             priority=result["priority"], status="Escalated" if result["escalate"] else "Open",
             sla_due=now+timedelta(hours=sla_hours))
    db.add(t); db.add(AuditLog(actor="chatbot",action="CREATE_TICKET",target=tid,detail=result["category"]))
    db.commit(); db.refresh(t)
    return t
