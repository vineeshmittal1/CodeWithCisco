from fastapi import APIRouter, HTTPException
from typing import List, Optional
from datetime import datetime, timedelta
from uuid import UUID
from models import *
from database import (
    agents_collection, 
    workflows_collection,
    contracts_collection,
    ledger_collection
)

router = APIRouter()

# Agent Discovery
@router.get("/agents/discover")
async def discover_agents(
    service_type: ServiceCategory,
    country: Optional[str] = None,
    compliance_required: List[ComplianceRegion] = None,
    max_cost: Optional[float] = None
) -> List[AgentOut]:
    """Find suitable agents based on requirements"""
    query = {
        "agent_type": service_type,
        "status": "active"
    }
    
    if country:
        query["country"] = country
    
    if compliance_required:
        query["compliance_zones"] = {"$all": compliance_required}
    
    if max_cost:
        query["capabilities.cost_range.max"] = {"$lte": max_cost}
    
    agents = await agents_collection.find(query).to_list(None)
    return agents

# Cross-node Communication
@router.post("/agents/{agent_id}/communicate")
async def agent_communication(
    agent_id: UUID,
    target_agent_id: UUID,
    message: dict,
):
    """Handle secure communication between agents"""
    source_agent = await agents_collection.find_one({"_id": agent_id})
    target_agent = await agents_collection.find_one({"_id": target_agent_id})
    
    if not source_agent or not target_agent:
        raise HTTPException(status_code=404, detail="Agent not found")
        
    # Log the communication
    await ledger_collection.insert_one({
        "timestamp": datetime.utcnow(),
        "event_type": "agent_communication",
        "source_agent": agent_id,
        "target_agent": target_agent_id,
        "message_hash": hash(str(message))  # Simple hash for demo
    })
    
    return {"status": "message_forwarded"}

# Data Sharing Contract
@router.post("/contracts/create")
async def create_data_contract(
    source_agent: UUID,
    target_agent: UUID,
    data_scope: List[str],
    duration_days: int
):
    """Create a data sharing contract between agents"""
    source = await agents_collection.find_one({"_id": source_agent})
    target = await agents_collection.find_one({"_id": target_agent})
    
    if not source or not target:
        raise HTTPException(status_code=404, detail="Agent not found")
        
    # Check compliance compatibility
    common_compliance = set(source["compliance_zones"]) & set(target["compliance_zones"])
    if not common_compliance:
        raise HTTPException(
            status_code=400, 
            detail="No compatible compliance zones between agents"
        )
    
    contract = {
        "source_agent": source_agent,
        "target_agent": target_agent,
        "data_scope": data_scope,
        "compliance_zones": list(common_compliance),
        "created_at": datetime.utcnow(),
        "expires_at": datetime.utcnow() + timedelta(days=duration_days),
        "status": "pending"
    }
    
    result = await contracts_collection.insert_one(contract)
    return {"contract_id": str(result.inserted_id)}
