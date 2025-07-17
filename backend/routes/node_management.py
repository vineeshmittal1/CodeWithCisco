from fastapi import APIRouter, HTTPException
from typing import List, Optional
from datetime import datetime
from uuid import UUID
from models import *
from database import (
    agents_collection, 
    workflows_collection,
    contracts_collection,
    ledger_collection
)

router = APIRouter()

# Basic Agent Communication
@router.post("/agents/{agent_id}/communicate")
async def agent_communication(
    agent_id: UUID,
    target_agent_id: UUID,
    message: dict
):
    """Simple communication between agents"""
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
        "message_type": message.get("type", "general")
    })
    
    return {"status": "message_sent"}

# Simple Agent Discovery
@router.get("/agents/discover")
async def discover_agents(
    service_type: ServiceCategory,
    country: Optional[str] = None
) -> List[AgentOut]:
    """Find agents based on service and country"""
    query = {"agent_type": service_type}
    
    if country:
        query["country"] = country
    
    agents = await agents_collection.find(query).to_list(None)
    return agents
