
import logging
from fastapi import APIRouter, Depends, HTTPException
from schemas.contract_schema import ContractCreateRequest
from services.contract_service import ContractService
from deps import get_db
from typing import Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/create")
async def create_contract(request: ContractCreateRequest, db: Any = Depends(get_db)):
    logger.info(f"Received contract creation request: {request}")
    service = ContractService(db)
    contract_data = request.dict()
    try:
        result = await service.create_contract(contract_data)
        contract_address = contract_data.get("contract_address")
        logger.info(f"Contract created in DB with id: {result.inserted_id}, contract_address: {contract_address}")
        return {"id": str(result.inserted_id), "contract_address": contract_address}
    except Exception as e:
        logger.error(f"Error in contract creation workflow: {e}")
        raise HTTPException(status_code=500, detail="Contract creation failed. Check server logs for details.")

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
