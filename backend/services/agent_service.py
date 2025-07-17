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
