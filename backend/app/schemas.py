
from pydantic import BaseModel, Field
from typing import Optional

class ChatRequest(BaseModel):
    session_id: str = Field(default="")
    message: str = Field(min_length=1, max_length=4000)
    customer_name: str = ""
    customer_phone: str = ""

class TicketCreate(BaseModel):
    session_id: str = ""
    message: str
    customer_name: str = ""
    customer_phone: str = ""

class TicketUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    assigned_to: Optional[str] = None
    resolution: Optional[str] = None
