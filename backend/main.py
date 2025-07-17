from fastapi import FastAPI, Request, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from utils.analysis import analyze_problem_description

from services.agent_service import AgentService
from services.job_service import JobService
from services.contract_service import ContractService
from services.fallback_service import FallbackService

load_dotenv()

app = FastAPI()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = AsyncIOMotorClient(MONGO_URI)
db = client[os.getenv("MONGO_DB", "support_platform")]

# MongoDB collections for chatbot demo compatibility
agents_collection = db.agents
workflows_collection = db.workflows
contracts_collection = db.contracts
sessions_collection = db.sessions
ledger_collection = db.ledger

agent_service = AgentService(db)
job_service = JobService(db)
contract_service = ContractService(db)
fallback_service = FallbackService(db)

app.state.db = db

from routes.jobs import router as jobs_router
from routes.fallback import router as fallback_router
from routes.withdraw import router as withdraw_router
from routes.admin_routes import router as admin_router
from routes.agent_routes import router as agent_routes_router
from routes.user_routes import router as user_routes_router
<<<<<<< Updated upstream
from routes.contracts_routes import router as contracts_router
from routes.chat_ticket import router as chat_ticket_router
=======
from routes.api import router as api_router
from routes.chatbot import router as chatbot_router
>>>>>>> Stashed changes

app.include_router(agent_routes_router, prefix="/agents")
app.include_router(jobs_router, prefix="/jobs")
app.include_router(fallback_router, prefix="/fallback")
app.include_router(withdraw_router)
app.include_router(admin_router)
app.include_router(user_routes_router, prefix="/users")
<<<<<<< Updated upstream
app.include_router(contracts_router, prefix="/contracts")
app.include_router(chat_ticket_router, prefix="/chat-ticket")
=======
app.include_router(api_router, prefix="/api")
app.include_router(chatbot_router, prefix="/chatbot")
>>>>>>> Stashed changes

# --- Chatbot Demo Endpoint (from app.py) ---
class ChatRequest(BaseModel):
    session_id: str
    message: Optional[str] = ''

@app.post("/chat")
async def chat(request: ChatRequest):
    session_id = request.session_id
    message = (request.message or '').strip()
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id is required")
    session = await sessions_collection.find_one({"_id": session_id})
    if not session:
        session = {"_id": session_id, "step": 0}
        await sessions_collection.insert_one(session)
    if session['step'] == 0:
        await sessions_collection.update_one({"_id": session_id}, {"$set": {"step": 1}})
        return {
            "reply": "Welcome to Smart Fridge Support! Please describe your problem in detail including:\n" +
                    "1. What issues are you experiencing?\n" +
                    "2. Fridge model number (if known)\n" +
                    "3. When did the problem start?\n" +
                    "4. Any unusual sounds or behavior?",
            "example": "Example: My GF-123 fridge isn't cooling properly since yesterday. The compressor makes a loud noise."
        }
    if session['step'] == 1:
        await sessions_collection.update_one({"_id": session_id}, {"$set": {"step": 2, "problem": message, "initial_description": message}})
        problem_analysis = analyze_problem_description(message)
        available_agents = []
        for component in problem_analysis['components']:
            agents = await agents_collection.find({"capabilities.parts_handled": component, "status": "active"}).to_list(None)
            available_agents.extend(agents)
        service_options = {}
        for agent in available_agents:
            if agent['agent_type'] not in service_options:
                service_options[agent['agent_type']] = []
            service_options[agent['agent_type']].append({
                "id": str(agent['_id']),
                "name": agent['name'],
                "country": agent['country'],
                "rating": agent.get('rating', 'New'),
                "estimated_cost": agent.get('cost_estimate', {}).get(component, 'Variable'),
                "estimated_time": agent.get('average_time', 'To be determined')
            })
        await sessions_collection.update_one({"_id": session_id}, {"$set": {"available_agents": service_options, "problem_analysis": problem_analysis}})
        service_summaries = []
        for service_type, agents in service_options.items():
            service_summaries.append(
                f"\n{service_type.title()} Options:\n" + "\n".join([
                    f"  • {agent['name']} ({agent['country']})" +
                    f" - Rating: {agent['rating']}" +
                    f" - Est. Cost: ${agent['estimated_cost']}"
                    for agent in agents
                ])
            )
        return {
            "reply": (
                f"Based on your description, we understand:\n\n"
                f"📝 Problem Type: {problem_analysis['type']}\n"
                f"🔧 Likely Components: {', '.join(problem_analysis['components'])}\n"
                f"⚡ Priority Level: {problem_analysis['priority']}\n\n"
                f"Available Service Options:" +
                "".join(service_summaries) +
                f"\n\nWhat would you like to do?\n"
                f"1. Choose service providers\n"
                f"2. Modify problem description\n"
                f"3. Let system auto-select optimal providers"
            ),
            "analysis": problem_analysis,
            "service_options": service_options,
            "options": ["choose services", "modify description", "auto select"]
        }
    if session['step'] == 2:
        low = message.lower()
        if low == "choose services":
            await sessions_collection.update_one({"_id": session_id}, {"$set": {"step": 3}})
            return {
                "reply": "Please select providers for each service type by replying with their numbers:\n" +
                        "Example: 'Manufacturer: 1, Repair: 2'\n\n" +
                        "Available providers:\n" +
                        "\n".join([
                            f"{service_type}:\n" +
                            "\n".join([f"{idx+1}. {agent['name']} - ${agent['estimated_cost']}"
                                     for idx, agent in enumerate(agents)])
                            for service_type, agents in session['available_agents'].items()
                        ]),
                "options": "free_text"
            }
        elif low == "auto select":
            counter = await db.counters.find_one_and_update({"_id": "ticket_id"}, {"$inc": {"seq": 1}}, upsert=True, return_document=True)
            ticket_id = str(counter["seq"])
            await workflows_collection.insert_one({"_id": ticket_id, "problem": session["problem"], "status": "open", "created_at": datetime.utcnow()})
            await sessions_collection.update_one({"_id": session_id}, {"$set": {"step": 3}})
            return {"reply": f"Your ticket #{ticket_id} has been created.", "ticket_id": ticket_id}
        if low in ['modify problem', 'no']:
            await sessions_collection.update_one({"_id": session_id}, {"$set": {"step": 1}})
            return {"reply": "Sure, please describe your problem again."}
        return {
            "reply": "Please reply \"raise ticket\" or \"modify problem\".",
            "options": ["raise ticket", "modify problem"]
        }
    return {"reply": "Thank you! If you have another issue, send any message to start over."}

# --- End Chatbot Demo Endpoint ---

# ...existing modular API endpoints and routers remain unchanged...
