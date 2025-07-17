from fastapi import APIRouter, HTTPException, Body
from services.agent_ranking import NeuralAgentRankingService
import os

router = APIRouter()

@router.post("/agent-consortiums")
async def get_agent_consortiums(
    product_type: str = Body(...),
    customer_country: str = Body(...),
    fault_type: str = Body(...),
    urgency_level: int = Body(...),
    max_budget: int = Body(...),
    max_response_time: int = Body(...)
):
    """Return ranked agent consortiums for a ticket scenario."""
    # Load agents from CSV (for demo/testing)
    csv_path = os.path.join(os.path.dirname(__file__), "..", "agents_test_data.csv")
    if not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="Agent data not found.")
    import csv
    agents = []
    with open(csv_path, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            agent = {
                "_id": str(row['id']),
                "name": str(row['name']),
                "agent_type": str(row['agent_type']),
                "country": str(row['country']),
                "trust_score": float(row['trust_score']),
                "current_load": int(row['current_load']),
                "max_concurrent_tasks": int(row['max_concurrent_tasks']),
                "total_tasks_completed": int(row['total_tasks_completed']),
                "average_response_time": float(row['average_response_time']),
                "compliance_zones": [str(row['compliance_zone'])],
                "capabilities": [{
                    "service_type": str(row['service_type']),
                    "success_rate": float(row['success_rate']),
                    "cost_range": {
                        "min": float(row['cost_min']),
                        "max": float(row['cost_max'])
                    }
                }],
                "status": "active",
                "product_type": str(row.get('product_type', ''))
            }
            agents.append(agent)

    # Filter by product_type if provided
    filtered_agents = [a for a in agents if a.get('product_type', '').lower() == product_type.lower()]
    if not filtered_agents:
        filtered_agents = agents  # fallback to all if none match

    requirements = {
        "fault_type": fault_type,
        "customer_country": customer_country,
        "product_type": product_type,
        "urgency_level": urgency_level,
        "max_budget": max_budget,
        "max_response_time": max_response_time
    }

    ranking_service = NeuralAgentRankingService()
    consortiums = await ranking_service.rank_agent_consortiums(filtered_agents, requirements)
    # Return top 10
    return {"consortiums": consortiums[:10]}
