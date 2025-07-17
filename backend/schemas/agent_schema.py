from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

class AgentRegister(BaseModel):
    name: str
    type: str
    email: EmailStr
    password: str
    phone: str
    region: str
    sub_region: Optional[str]
    company_name: str
    location: str
    trust_score: Optional[float] = 0.0
    cost_per_task: Optional[float] = None
    sla: Optional[int] = None
    available: Optional[bool] = True
    auth_token_hash: Optional[str] = None

class AgentDocument(BaseModel):
    document_type: str
    document_url: str
    uploaded_at: Optional[datetime] = None

class AgentOut(BaseModel):
    id: str
    name: str
    type: str
    region: str
    sub_region: Optional[str]
    company_name: str
    email: EmailStr
    location: str
    documents: List[AgentDocument] = []
    status: str
    trust_score: float
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    cost_per_task: Optional[float] = None
    sla: Optional[int] = None
    available: Optional[bool] = True
    auth_token_hash: Optional[str] = None

class AgentLogin(BaseModel):
    email: EmailStr
    password: str
    name: Optional[str]
    auth_token: Optional[str]
