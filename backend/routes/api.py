from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from datetime import datetime, timedelta
from database import db, agents_collection, workflows_collection, contracts_collection, ledger_collection
from models import *
from services.agent_ranking import AgentRankingService
from . import agent_consortium

router = APIRouter()
# ...existing code...

# Register agent consortium router
router.include_router(agent_consortium.router, prefix="/agent-consortium")

# Ticket Management
@router.get("/tickets", response_model=TicketListResponse)
async def list_tickets():
    tickets = await workflows_collection.find().to_list(length=100)
    return {"tickets": tickets}

# Agent Recommendation with Ranking
@router.post("/agents/recommend", response_model=AgentRecommendationResponse)
async def recommend_agents(request: AgentRecommendationRequest):
    """Get ranked list of agents for user selection"""
    # Find suitable agents that match the service type and compliance
    query = {
        "capabilities.service_type": request.fault_type,
        "status": "active"
    }
    
    # Add country-based compliance filtering
    compliance_map = {
        "DE": "gdpr", "IN": "pdpb", "BR": "lgpd", "JP": "gdpr"
    }
    required_compliance = compliance_map.get(request.customer_country, "gdpr")
    query["compliance_zones"] = {"$in": [required_compliance]}
    
    agents = await agents_collection.find(query).to_list(length=None)
    
    if not agents:
        return AgentRecommendationResponse(
            agents=[], 
            total_found=0, 
            message=f"No agents available for {request.fault_type} service in {request.customer_country}"
        )
    
    # Rank agents using ranking service
    ranking_service = AgentRankingService()
    requirements = {
        "fault_type": request.fault_type,
        "customer_country": request.customer_country,
        "max_budget": request.max_budget or 10000,
        "max_response_time": request.max_response_time or 72,
        "urgency": request.urgency_level
    }
    
    ranked_agents = await ranking_service.rank_agents(agents, requirements)
    
    # Convert to RankedAgent model format
    response_agents = []
    for agent in ranked_agents[:10]:  # Top 10 agents
        # Find estimated cost and time for the specific service
        estimated_cost = None
        estimated_time = None
        success_rate = 0.5
        
        for capability in agent.get("capabilities", []):
            if capability.get("service_type") == request.fault_type:
                cost_range = capability.get("cost_range", {})
                estimated_cost = cost_range.get("min", 0)
                estimated_time = capability.get("average_time", 24)
                success_rate = capability.get("success_rate", 0.5)
                break
        
        ranked_agent = RankedAgent(
            id=str(agent.get("_id", agent.get("id"))),
            name=agent.get("name"),
            agent_type=agent.get("agent_type"),
            country=agent.get("country"),
            ranking_score=agent.get("ranking_score", 0),
            ranking_details=agent.get("ranking_details", {}),
            estimated_cost=estimated_cost,
            estimated_time=estimated_time,
            trust_score=agent.get("trust_score", 0.5),
            success_rate=success_rate,
            current_load=agent.get("current_load", 0),
            capabilities=agent.get("capabilities", [])
        )
        response_agents.append(ranked_agent)
    
    return AgentRecommendationResponse(
        agents=response_agents,
        total_found=len(ranked_agents),
        message=f"Found {len(ranked_agents)} suitable agents, showing top {len(response_agents)}"
    )

@router.post("/agents/select")
async def select_agents(request: AgentSelectionRequest):
    """Allow user to select specific agents for their ticket"""
    # Validate ticket exists
    ticket = await workflows_collection.find_one({"_id": request.ticket_id})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Validate selected agents exist and are available
    selected_agents = []
    for agent_id in request.selected_agent_ids:
        agent = await agents_collection.find_one({"_id": agent_id})
        if not agent:
            raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found")
        if agent.get("status") != "active":
            raise HTTPException(status_code=400, detail=f"Agent {agent_id} is not active")
        selected_agents.append(agent)
    
    # Update ticket with user's selected agents
    await workflows_collection.update_one(
        {"_id": request.ticket_id},
        {"$set": {
            "selected_agents": request.selected_agent_ids,
            "status": "agents_selected",
            "selection_timestamp": datetime.utcnow(),
            "selected_agent_details": [
                {
                    "agent_id": str(agent["_id"]),
                    "name": agent["name"],
                    "type": agent["agent_type"],
                    "country": agent["country"]
                } for agent in selected_agents
            ]
        }}
    )
    
    # Log the selection in ledger
    await ledger_collection.insert_one({
        "timestamp": datetime.utcnow(),
        "event_type": "agent_selection",
        "entity_id": request.ticket_id,
        "details": {
            "selected_agents": request.selected_agent_ids,
            "selection_count": len(request.selected_agent_ids)
        },
        "hash": f"selection_{request.ticket_id}_{datetime.utcnow().timestamp()}"
    })
    
    return {
        "message": "Agents selected successfully", 
        "ticket_id": request.ticket_id,
        "selected_count": len(selected_agents),
        "selected_agents": [agent["name"] for agent in selected_agents]
    }

# Orchestration
@router.post("/orchestrate", response_model=OrchestrateOut)
async def orchestrate_workflow(request: OrchestrateIn):
    # 1. Validate ticket exists
    ticket = await workflows_collection.find_one({"_id": request.ticket_id})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # 2. Check if agents are already selected by user
    agents = []
    if "selected_agents" in ticket and ticket["selected_agents"]:
        # Use user-selected agents
        agent_ids = ticket["selected_agents"]
        for agent_id in agent_ids:
            agent = await agents_collection.find_one({"_id": agent_id})
            if agent and agent.get("status") == "active":
                agents.append(agent)
        
        if not agents:
            raise HTTPException(status_code=400, detail="Selected agents are no longer available")
    else:
        # Fallback: Find suitable agents automatically (existing logic)
        agents = await agents_collection.find({
            "services": request.fault_type,
            "compliance_zones": {"$in": [request.customer_country]}
        }).to_list(length=None)
    
    if not agents:
        raise HTTPException(status_code=404, detail="No suitable agents found")
    
    # 3. Create optimal workflow with selected/found agents
    workflow_steps = []
    total_cost = 0
    total_time = 0
    
    for agent in agents:
        # Find the cost for the specific fault type
        estimated_cost = 0
        estimated_time = 24  # default
        
        for capability in agent.get("capabilities", []):
            if capability.get("service_type") == request.fault_type:
                cost_range = capability.get("cost_range", {})
                estimated_cost = cost_range.get("min", 0)
                estimated_time = capability.get("average_time", 24)
                break
        
        step = WorkflowStep(
            agent_id=agent["_id"],
            action=request.fault_type,
            estimated_cost=estimated_cost,
            estimated_time=estimated_time,
            data_requirements=["device_data", "customer_data"]
        )
        workflow_steps.append(step)
        total_cost += step.estimated_cost
        total_time = max(total_time, step.estimated_time)  # Parallel execution
    
    # 4. Update ticket with workflow
    await workflows_collection.update_one(
        {"_id": request.ticket_id},
        {"$set": {
            "workflow_steps": [step.dict() for step in workflow_steps],
            "status": "orchestrated",
            "total_estimated_cost": total_cost,
            "total_estimated_time": total_time,
            "orchestration_timestamp": datetime.utcnow()
        }}
    )
    
    # 5. Log orchestration in ledger
    await ledger_collection.insert_one({
        "timestamp": datetime.utcnow(),
        "event_type": "workflow_orchestrated",
        "entity_id": request.ticket_id,
        "details": {
            "agent_count": len(agents),
            "total_cost": total_cost,
            "total_time": total_time,
            "agents_used": [str(agent["_id"]) for agent in agents]
        },
        "hash": f"orchestration_{request.ticket_id}_{datetime.utcnow().timestamp()}"
    })
    
    return OrchestrateOut(
        ticket_id=request.ticket_id,
        workflow_steps=workflow_steps,
        total_cost=total_cost,
        total_time=total_time,
        required_contracts=[f"contract_{agent['_id']}" for agent in agents]
    )

# Provenance Ledger
@router.get("/ledger", response_model=List[LedgerEvent])
async def get_ledger():
    events = await ledger_collection.find().sort("timestamp", -1).limit(100).to_list(length=100)
    return events

# Test endpoint to demo ranking algorithm
@router.get("/agents/test-ranking")
async def test_agent_ranking():
    """Test endpoint to demonstrate agent ranking functionality"""
    # Get some sample agents
    agents = await agents_collection.find({"status": "active"}).limit(5).to_list(length=5)
    
    if not agents:
        return {"message": "No agents found in database"}
    
    # Sample requirements
    test_requirements = {
        "fault_type": "repair",
        "customer_country": "DE",
        "max_budget": 5000,
        "max_response_time": 48,
        "urgency": "high"
    }
    
    # Rank the agents
    ranking_service = AgentRankingService()
    ranked_agents = await ranking_service.rank_agents(agents, test_requirements)
    
    # Return simplified ranking results
    results = []
    for i, agent in enumerate(ranked_agents, 1):
        results.append({
            "rank": i,
            "name": agent.get("name"),
            "score": agent.get("ranking_score"),
            "country": agent.get("country"),
            "trust_score": agent.get("trust_score"),
            "current_load": agent.get("current_load", 0),
            "explanation": agent.get("ranking_details", {})
        })
    
    return {
        "test_requirements": test_requirements,
        "ranked_agents": results,
        "ranking_explanation": "Agents ranked by weighted composite score considering trust, cost, response time, success rate, availability, and compliance"
    }
