from motor.motor_asyncio import AsyncIOMotorCollection
from datetime import datetime

class AgentModel:
    def __init__(self, collection: AsyncIOMotorCollection):
        self.collection = collection

    async def create_agent(self, agent_data: dict):
        agent_data["created_at"] = datetime.utcnow()
        agent_data["updated_at"] = datetime.utcnow()
        agent_data["status"] = agent_data.get("status", "pending_documents")
        agent_data["documents"] = agent_data.get("documents", [])
        agent_data["trust_score"] = agent_data.get("trust_score", 0.0)
        agent_data["cost_per_task"] = agent_data.get("cost_per_task")
        agent_data["sla"] = agent_data.get("sla")
        agent_data["available"] = agent_data.get("available", True)
        agent_data["auth_token_hash"] = agent_data.get("auth_token_hash")
        return await self.collection.insert_one(agent_data)

    async def upload_documents(self, agent_id, documents):
        update = {"$push": {"documents": {"$each": documents}}, "$set": {"status": "pending_approval", "updated_at": datetime.utcnow()}}
        return await self.collection.update_one({"_id": agent_id}, update)

    async def verify_agent(self, agent_id, status):
        update = {"$set": {"status": status, "updated_at": datetime.utcnow(), "verification_timestamp": datetime.utcnow()}}
        return await self.collection.update_one({"_id": agent_id}, update)

    async def find_verified_agents(self, filters):
        query = {"status": "verified"}
        query.update({k: v for k, v in filters.items() if v is not None})
        return await self.collection.find(query).to_list(length=100)

    async def find_by_email(self, email):
        return await self.collection.find_one({"email": email})

    async def find_by_id(self, agent_id):
        return await self.collection.find_one({"_id": agent_id})

    async def find_by_role(self, role: str):
        return await self.collection.find({"type": role, "available": True}).to_list(length=100)

    async def update_availability(self, agent_id, available: bool):
        return await self.collection.update_one({"_id": agent_id}, {"$set": {"available": available}})
