# Use FastAPI instead of Flask
from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
from motor.motor_asyncio import AsyncIOMotorClient
from os import environ
from dotenv import load_dotenv
from datetime import datetime
from utils.analysis import analyze_problem_description

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI()

# MongoDB connection
client = AsyncIOMotorClient(environ.get("MONGODB_URL", "mongodb://localhost:27017"))
db = client[environ.get("DATABASE_NAME", "codeWithCisco")]

# MongoDB collections
agents_collection = db.agents
workflows_collection = db.workflows
contracts_collection = db.contracts
sessions_collection = db.sessions

# Import routers
from routes.api import router as api_router

# Include routers
app.include_router(api_router, prefix="/api/v1")

class ChatRequest(BaseModel):
    session_id: str
    message: Optional[str] = ''

@app.post("/chat")
async def chat(request: ChatRequest):
    session_id = request.session_id
    message = (request.message or '').strip()

    if not session_id:
        raise HTTPException(status_code=400, detail="session_id is required")

    # Initialize or retrieve session
    session = await sessions_collection.find_one({"_id": session_id})
    if not session:
        session = {"_id": session_id, "step": 0}
        await sessions_collection.insert_one(session)

    # Step 0: Initial greeting and problem inquiry
    if session['step'] == 0:
        await sessions_collection.update_one(
            {"_id": session_id},
            {"$set": {"step": 1}}
        )
        return {
            "reply": "Welcome to Smart Fridge Support! Please describe your problem in detail including:\n" +
                    "1. What issues are you experiencing?\n" +
                    "2. Fridge model number (if known)\n" +
                    "3. When did the problem start?\n" +
                    "4. Any unusual sounds or behavior?",
            "example": "Example: My GF-123 fridge isn't cooling properly since yesterday. The compressor makes a loud noise."
        }

    # Step 1: Analyze problem and show diagnosis
    if session['step'] == 1:
        # Store the initial problem description
        await sessions_collection.update_one(
            {"_id": session_id},
            {
                "$set": {
                    "step": 2,
                    "problem": message,
                    "initial_description": message
                }
            }
        )
        
        # Extract key information (you can enhance this with AI analysis)
        problem_analysis = analyze_problem_description(message)
        
        # Find available agents for the required components
        available_agents = []
        for component in problem_analysis['components']:
            agents = await agents_collection.find({
                "capabilities.parts_handled": component,
                "status": "active"
            }).to_list(None)
            available_agents.extend(agents)

        # Group agents by service type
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

        await sessions_collection.update_one(
            {"_id": session_id},
            {"$set": {
                "available_agents": service_options,
                "problem_analysis": problem_analysis
            }}
        )

        service_summaries = []
        for service_type, agents in service_options.items():
            service_summaries.append(
                f"\n{service_type.title()} Options:\n" + "\n".join([
                    f"  • {agent['name']} ({agent['country']})"
                    f" - Rating: {agent['rating']}"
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

    # Step 2: handle service selection or modification
    if session['step'] == 2:
        low = message.lower()
        if low == "choose services":
            await sessions_collection.update_one(
                {"_id": session_id},
                {"$set": {"step": 3}}
            )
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
            # Create ticket with auto-selected optimal providers
            counter = await db.counters.find_one_and_update(
                {"_id": "ticket_id"},
                {"$inc": {"seq": 1}},
                upsert=True,
                return_document=True
            )
            ticket_id = str(counter["seq"])
            
            # Create workflow/ticket
            await workflows_collection.insert_one({
                "_id": ticket_id,
                "problem": session["problem"],
                "status": "open",
                "created_at": datetime.utcnow()
            })
            
            await sessions_collection.update_one(
                {"_id": session_id},
                {"$set": {"step": 3}}
            )
            return {"reply": f"Your ticket #{ticket_id} has been created.", "ticket_id": ticket_id}
            
        if low in ['modify problem', 'no']:
            await sessions_collection.update_one(
                {"_id": session_id},
                {"$set": {"step": 1}}
            )
            return {"reply": "Sure, please describe your problem again."}
        return {
            "reply": "Please reply \"raise ticket\" or \"modify problem\".",
            "options": ["raise ticket", "modify problem"]
        }

    # After ticket created or any additional messages
    return {"reply": "Thank you! If you have another issue, send any message to start over."}

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=5000, reload=True)