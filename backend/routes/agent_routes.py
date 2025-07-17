from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from schemas.agent_schema import AgentRegister, AgentLogin, AgentOut, AgentDocument
from services.agent_service import AgentService
from utils.auth import get_current_admin, create_access_token, verify_password, get_password_hash
from utils.agent_auth import get_current_agent
from typing import List, Optional, Any
from deps import get_db

router = APIRouter()

@router.post("/register")
async def register_agent(agent: AgentRegister, db: Any = Depends(get_db)):
    agent_dict = agent.dict()
    service = AgentService(db)
    result = await service.register_agent(agent_dict)
    return {"id": str(result.inserted_id)}

@router.post("/upload-docs/{agent_id}")
async def upload_docs(agent_id: str, documents: List[AgentDocument], db: Any = Depends(get_db), agent=Depends(get_current_agent)):
    if not documents:
        raise HTTPException(status_code=400, detail="No documents uploaded")
    service = AgentService(db)
    await service.upload_documents(agent_id, [doc.dict() for doc in documents])
    return {"status": "pending_approval"}

@router.patch("/verify/{agent_id}")
async def verify_agent(agent_id: str, status: str, db: Any = Depends(get_db), admin=Depends(get_current_admin)):
    if status not in ["verified", "rejected"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    service = AgentService(db)
    await service.verify_agent(agent_id, status)
    return {"status": status}

@router.post("/login")
async def login_agent(login: AgentLogin, db: Any = Depends(get_db)):
    service = AgentService(db)
    agent = await service.find_by_email(login.email)
    if not agent:
        raise HTTPException(status_code=401, detail="Agent not found")
    if not await verify_password(login.password, agent["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = await create_access_token({"agent_id": str(agent["_id"]), "role": "agent", "verified": agent["status"] == "verified"})
    return {"access_token": token, "verified": agent["status"] == "verified"}

@router.get("/available", response_model=List[AgentOut])
async def get_available_agents(
    region: Optional[str] = None, 
    type: Optional[str] = None, 
    sub_region: Optional[str] = None, 
    product_type: Optional[str] = None,
    db: Any = Depends(get_db)
):
    filters = {
        "region": region, 
        "type": type, 
        "sub_region": sub_region,
        "product_type": product_type
    }
    service = AgentService(db)
    agents = await service.find_verified_agents(filters)
    return agents

@router.get("/recommend")
async def recommend_agents(
    product_type: Optional[str] = None,
    country: Optional[str] = None,
    urgency: Optional[str] = "medium",
    db: Any = Depends(get_db)
):
    """
    Recommend best agents based on product type and location
    """
    from services.agent_ranking import NeuralAgentRankingService
    
    # Load agents from CSV for now (later integrate with DB)
    ranking_service = NeuralAgentRankingService()
    
    try:
        # Get consortium recommendations
        consortiums = await ranking_service.rank_agent_consortiums_from_csv(
            customer_country=country or "US",
            urgency_level=urgency,
            product_type=product_type or "fridge"
        )
        
        return {
            "recommended_consortiums": consortiums[:5],  # Top 5 consortiums
            "product_type": product_type,
            "country": country,
            "urgency": urgency,
            "message": f"Found {len(consortiums)} agent consortiums for {product_type} repair"
        }
    except Exception as e:
        # Fallback to basic filtering
        filters = {"product_type": product_type, "country": country}
        service = AgentService(db)
        agents = await service.find_verified_agents(filters)
        
        return {
            "recommended_agents": agents[:10],  # Top 10 individual agents
            "product_type": product_type,
            "country": country,
            "urgency": urgency,
            "message": f"Found {len(agents)} agents for {product_type} repair",
            "fallback": True
        }
