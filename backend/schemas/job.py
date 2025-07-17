from pydantic import BaseModel, Field
from typing import Dict, Optional

class JobCreate(BaseModel):
    customer_id: str
    issue_description: str
    selected_agents: Dict[str, str]
    fallback_enabled: bool = True

class JobOut(BaseModel):
    _id: str
    customer_id: str
    issue_description: str
    selected_agents: Dict[str, str]
    status: str
    fallback_enabled: bool
    contract_id: Optional[str]
