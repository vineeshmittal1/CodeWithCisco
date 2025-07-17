from models.agent_model import AgentModel
from utils.auth import get_password_hash, verify_password, create_access_token

class AgentService:
    def __init__(self, db):
        self.model = AgentModel(db.agents)

    async def register_agent(self, agent_data):
        password = agent_data.pop("password", None)
        if not password:
            raise ValueError("Password is required for agent registration.")
        # Check for unique email
        if await self.model.collection.find_one({"email": agent_data["email"]}):
            raise ValueError("Email already exists.")
        # Check for unique phone
        if await self.model.collection.find_one({"phone": agent_data["phone"]}):
            raise ValueError("Phone already exists.")
        agent_data["password"] = await get_password_hash(password)
        return await self.model.create_agent(agent_data)

    async def login_agent(self, name, auth_token):
        agent = await self.model.collection.find_one({"name": name})
        if agent and await verify_password(auth_token, agent["auth_token_hash"]):
            token = await create_access_token({"agent_id": str(agent["_id"]), "name": name})
            return token
        return None

    async def get_available_agents(self, role):
        return await self.model.find_by_role(role)

    async def find_by_email(self, email):
        return await self.model.collection.find_one({"email": email})

    async def verify_agent(self, agent_id, status):
        """Update agent verification status"""
        return await self.model.collection.update_one(
            {"_id": agent_id},
            {"$set": {"status": status}}
        )

    async def upload_documents(self, agent_id, documents):
        """Upload agent verification documents"""
        return await self.model.collection.update_one(
            {"_id": agent_id},
            {"$set": {"documents": documents, "status": "pending"}}
        )

    async def find_verified_agents(self, filters):
        """Find verified agents with optional filtering"""
        query = {"status": "verified"}
        
        # Add filters if provided
        if filters.get("region"):
            query["region"] = filters["region"]
        if filters.get("type"):
            query["agent_type"] = filters["type"]
        if filters.get("sub_region"):
            query["sub_region"] = filters["sub_region"]
        if filters.get("product_type"):
            query["product_type"] = filters["product_type"]
        if filters.get("country"):
            query["country"] = filters["country"]
        
        # Remove None values
        query = {k: v for k, v in query.items() if v is not None}
        
        agents = await self.model.collection.find(query).to_list(length=None)
        return agents
