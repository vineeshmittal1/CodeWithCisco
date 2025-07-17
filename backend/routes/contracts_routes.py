from fastapi import APIRouter, Depends, HTTPException
from schemas.contract_schema import ContractCreateRequest
from services.contract_service import ContractService
from deps import get_db
from typing import Any

router = APIRouter()

@router.post("/create")
async def create_contract(request: ContractCreateRequest, db: Any = Depends(get_db)):
    service = ContractService(db)
    result = await service.create_contract(request.dict())
    return {"id": str(result.inserted_id)}

@router.post("/{contract_id}/verify")
async def verify_objective(contract_id: str, agent_id: str, db: Any = Depends(get_db)):
    service = ContractService(db)
    await service.mark_objective_complete(contract_id, agent_id)
    return {"status": "objective_verified"}

@router.post("/{contract_id}/agent/withdraw")
async def agent_withdraw(contract_id: str, agent_id: str, db: Any = Depends(get_db)):
    service = ContractService(db)
    await service.agent_withdraw(contract_id, agent_id)
    return {"status": "withdrawal_processed"}
