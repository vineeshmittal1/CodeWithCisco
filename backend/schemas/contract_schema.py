from pydantic import BaseModel, Field
from typing import List, Optional

class AgentInContract(BaseModel):
    agent_id: str
    role: str
    objective_description: str
    cost_estimate: float
    SLA_terms: str
    expected_completion_time: int
    dependencies: Optional[List[str]] = []

class ContractCreateRequest(BaseModel):
    user_id: str
    agents: List[AgentInContract]
    total_cost: float

class ContractOut(BaseModel):
    id: str
    user_id: str
    agents: List[AgentInContract]
    contract_address: str
    status: str
    total_cost: float
