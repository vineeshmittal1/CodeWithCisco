from fastapi import APIRouter, Depends, HTTPException
from schemas.job import JobCreate, JobOut
from services.job_service import JobService
from services.contract_service import ContractService
from typing import Optional

router = APIRouter()

@router.post("/create")
async def create_job(job: JobCreate, job_service: JobService = Depends(), contract_service: ContractService = Depends()):
    job_result = await job_service.create_job(job.dict())
    contract_data = {
        "job_id": str(job_result.inserted_id),
        "agents": list(job.selected_agents.values()),
        "cost_cap": 1000.0,
        "response_time": 24,
        "terms": "Standard terms",
        "fallback_logic": "auto",
        "created_at": "2025-07-17T00:00:00Z",
        "finalized": False
    }
    contract_result = await contract_service.create_contract(contract_data)
    await job_service.update_job(str(job_result.inserted_id), {"contract_id": str(contract_result.inserted_id), "status": "active"})
    return {"job_id": str(job_result.inserted_id), "contract_id": str(contract_result.inserted_id)}

@router.get("/{job_id}", response_model=Optional[JobOut])
async def get_job(job_id: str, job_service: JobService = Depends()):
    job = await job_service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
