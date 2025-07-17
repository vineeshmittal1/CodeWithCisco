from pydantic import BaseModel, Field
from typing import List, Optional

class ContractCreate(BaseModel):
    job_id: str
    agents: List[str]
    cost_cap: float
    response_time: int
    terms: str
    fallback_logic: str

class ContractOut(BaseModel):
    _id: str
    job_id: str
    agents: List[str]
    cost_cap: float
    response_time: int
    terms: str
    fallback_logic: str
    created_at: str
    finalized: bool
