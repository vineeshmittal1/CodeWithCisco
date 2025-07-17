from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from datetime import datetime, timedelta
from database import db, agents_collection, workflows_collection, contracts_collection, ledger_collection
from models import *

router = APIRouter()

# Ticket Management
@router.get("/tickets", response_model=TicketListResponse)
async def list_tickets():
    tickets = await workflows_collection.find().to_list(length=100)
    return {"tickets": tickets}

# Orchestration
@router.post("/orchestrate", response_model=OrchestrateOut)
async def orchestrate_workflow(request: OrchestrateIn):
    # 1. Validate ticket exists
    ticket = await workflows_collection.find_one({"_id": request.ticket_id})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # 2. Find suitable agents
    agents = await agents_collection.find({
        "services": request.fault_type,
        "compliance_zones": {"$in": [request.customer_country]}
    }).to_list(length=None)
    
    if not agents:
        raise HTTPException(status_code=404, detail="No suitable agents found")
    
    # 3. Create optimal workflow (simplified example)
    workflow_steps = []
    total_cost = 0
    total_time = 0
    
    for agent in agents:
        step = WorkflowStep(
            agent_id=agent["id"],
            action=request.fault_type,
            estimated_cost=agent["cost_estimate"].get(request.fault_type, 0),
            estimated_time=24,  # simplified
            data_requirements=["device_data", "customer_data"]
        )
        workflow_steps.append(step)
        total_cost += step.estimated_cost
        total_time += step.estimated_time
    
    # 4. Update ticket with workflow
    await workflows_collection.update_one(
        {"_id": request.ticket_id},
        {"$set": {
            "workflow_steps": [step.dict() for step in workflow_steps],
            "status": "assigned"
        }}
    )
    
    return OrchestrateOut(
        ticket_id=request.ticket_id,
        workflow_steps=workflow_steps,
        total_cost=total_cost,
        total_time=total_time,
        required_contracts=[f"contract_{agent['id']}" for agent in agents]
    )

# Provenance Ledger
@router.get("/ledger", response_model=List[LedgerEvent])
async def get_ledger():
    events = await ledger_collection.find().sort("timestamp", -1).limit(100).to_list(length=100)
    return events
