
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..db import get_db
from ..models.entities import User, Ticket, AuditLog, Conversation
from ..auth import hash_password, verify_password, create_token, current_user, require_roles
from ..schemas import ChatRequest, TicketCreate, TicketUpdate
from ..services.orchestrator import chat, create_ticket

router=APIRouter()

@router.post("/auth/register")
def register(username:str, password:str, role:str="agent", db:Session=Depends(get_db), user=Depends(require_roles("admin"))):
    if db.query(User).filter(User.username==username).first(): raise HTTPException(400,"Username already exists")
    u=User(username=username,password_hash=hash_password(password),role=role)
    db.add(u); db.commit()
    return {"message":"created","username":username,"role":role}

@router.post("/auth/token")
def token(form:OAuth2PasswordRequestForm=Depends(), db:Session=Depends(get_db)):
    u=db.query(User).filter(User.username==form.username).first()
    if not u or not verify_password(form.password,u.password_hash): raise HTTPException(401,"Invalid credentials")
    return {"access_token":create_token(u.username,u.role),"token_type":"bearer","role":u.role}

@router.get("/health")
def health():
    return {"status":"ok","service":"TE AI Customer Support"}

@router.post("/chat")
def chat_endpoint(req:ChatRequest, db:Session=Depends(get_db), user=Depends(current_user)):
    sid=req.session_id or user.username
    return chat(db,sid,req.message)

@router.post("/tickets")
def ticket_endpoint(req:TicketCreate, db:Session=Depends(get_db), user=Depends(current_user)):
    result=chat(db,req.session_id or user.username,req.message)
    t=create_ticket(db,result,req.message,req.customer_name,req.customer_phone)
    return {"ticket_id":t.ticket_id,"status":t.status,"category":t.category,"priority":t.priority}

@router.get("/tickets")
def tickets(db:Session=Depends(get_db), user=Depends(require_roles("agent","supervisor","admin"))):
    return db.query(Ticket).order_by(Ticket.created_at.desc()).limit(1000).all()

@router.patch("/tickets/{ticket_id}")
def update_ticket(ticket_id:str, req:TicketUpdate, db:Session=Depends(get_db), user=Depends(require_roles("agent","supervisor","admin"))):
    t=db.query(Ticket).filter(Ticket.ticket_id==ticket_id).first()
    if not t: raise HTTPException(404,"Ticket not found")
    for field in ["status","priority","assigned_to","resolution"]:
        value=getattr(req,field)
        if value is not None: setattr(t,field,value)
    t.updated_at=__import__("datetime").datetime.utcnow()
    db.add(AuditLog(actor=user.username,action="UPDATE_TICKET",target=ticket_id,detail=str(req.model_dump(exclude_none=True))))
    db.commit(); db.refresh(t)
    return t

@router.get("/analytics")
def analytics(db:Session=Depends(get_db), user=Depends(require_roles("agent","supervisor","admin"))):
    total=db.query(Ticket).count()
    open_n=db.query(Ticket).filter(Ticket.status.in_(["Open","In Progress","Escalated"])).count()
    escalated=db.query(Ticket).filter(Ticket.status=="Escalated").count()
    resolved=db.query(Ticket).filter(Ticket.status.in_(["Resolved","Closed"])).count()
    avg_conf=db.query(func.avg(Ticket.confidence)).scalar()
    return {"total_tickets":total,"open_tickets":open_n,"escalated":escalated,
            "resolved_or_closed":resolved,"resolution_rate":(resolved/total if total else 0),
            "avg_classifier_confidence":float(avg_conf or 0)}
