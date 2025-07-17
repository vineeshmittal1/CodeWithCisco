from models.agent_model import AgentModel
from utils.auth import get_password_hash, verify_password, create_access_token

class AgentService:
    def __init__(self, db):
        self.model = AgentModel(db.agents)

    async def register_agent(self, agent_data):
        agent_data["auth_token_hash"] = await get_password_hash(agent_data["auth_token_hash"])
        return await self.model.create_agent(agent_data)

    async def login_agent(self, name, auth_token):
        agent = await self.model.collection.find_one({"name": name})
        if agent and await verify_password(auth_token, agent["auth_token_hash"]):
            token = await create_access_token({"agent_id": str(agent["_id"]), "name": name})
            return token
        return None

    async def get_available_agents(self, role):
        return await self.model.find_by_role(role)
