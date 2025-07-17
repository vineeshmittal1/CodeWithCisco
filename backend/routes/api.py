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

# Agent Registry
@router.post("/agents", response_model=AgentOut)
async def register_agent(agent: AgentIn):
    agent_dict = agent.dict()
    agent_dict["created_at"] = datetime.utcnow()
    agent_dict["id"] = str(await db.counters.find_one_and_update(
        {"_id": "agent_id"},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True
    )["seq"])
    
    await agents_collection.insert_one(agent_dict)
    return agent_dict

@router.get("/agents", response_model=List[AgentOut])
async def query_agents(service: Optional[str] = None, country: Optional[str] = None):
    query = {}
    if service:
        query["services"] = service
    if country:
        query["country"] = country
    
    agents = await agents_collection.find(query).to_list(length=100)
    return agents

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

# Contract Management
@router.post("/contracts/offer", response_model=ContractOfferResponse)
async def create_contract_offer(offer: ContractOffer):
    contract_id = str(await db.counters.find_one_and_update(
        {"_id": "contract_id"},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True
    )["seq"])
    
    contract = {
        "_id": contract_id,
        **offer.dict(),
        "status": "pending",
        "signed_parties": [],
        "created_at": datetime.utcnow(),
        "expires_at": datetime.utcnow() + timedelta(days=offer.duration_days)
    }
    
    await contracts_collection.insert_one(contract)
    
    return ContractOfferResponse(
        contract_id=contract_id,
        status="pending",
        signature_requirements=offer.parties
    )

@router.post("/contracts/accept", response_model=ContractStatus)
async def accept_contract(acceptance: ContractAccept):
    # Add signature to contract
    result = await contracts_collection.find_one_and_update(
        {"_id": acceptance.contract_id},
        {"$addToSet": {"signed_parties": acceptance.party_id}},
        return_document=True
    )
    
    if not result:
        raise HTTPException(status_code=404, detail="Contract not found")
    
    # Check if all parties have signed
    if set(result["signed_parties"]) == set(result["parties"]):
        await contracts_collection.update_one(
            {"_id": acceptance.contract_id},
            {"$set": {"status": "active"}}
        )
        result["status"] = "active"
    
    return result

@router.get("/contracts/status/{contract_id}", response_model=ContractStatus)
async def get_contract_status(contract_id: str):
    contract = await contracts_collection.find_one({"_id": contract_id})
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    return contract

# Provenance Ledger
@router.get("/ledger", response_model=List[LedgerEvent])
async def get_ledger():
    events = await ledger_collection.find().sort("timestamp", -1).limit(100).to_list(length=100)
    return events
