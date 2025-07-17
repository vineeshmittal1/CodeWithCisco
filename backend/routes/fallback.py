from fastapi import APIRouter, Depends, HTTPException
from services.fallback_service import FallbackService
from services.job_service import JobService
from services.agent_service import AgentService

router = APIRouter()

@router.post("/replace")
async def replace_agent(job_id: str, withdrawn_agent_id: str, fallback_service: FallbackService = Depends(), job_service: JobService = Depends(), agent_service: AgentService = Depends()):
    job = await job_service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    original_agent = await agent_service.model.find_by_id(withdrawn_agent_id)
    candidates = await agent_service.get_available_agents(original_agent["type"])
    replacement = await fallback_service.find_fallback(original_agent, candidates)
    if replacement:
        await job_service.update_job(job_id, {f"selected_agents.{original_agent['type']}": replacement["_id"]})
        await fallback_service.audit_replacement(job_id, withdrawn_agent_id, replacement["_id"])
        return {"replaced": True, "replacement_id": replacement["_id"]}
    else:
        # Placeholder for notification/webhook
        return {"replaced": False, "action": "manual_confirmation_required"}
