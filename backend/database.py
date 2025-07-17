from motor.motor_asyncio import AsyncIOMotorClient
from os import environ
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# MongoDB connection
client = AsyncIOMotorClient(environ.get("MONGODB_URL", "mongodb://localhost:27017"))
db = client[environ.get("DATABASE_NAME", "codeWithCisco")]

# MongoDB collections
agents_collection = db.agents
workflows_collection = db.workflows
contracts_collection = db.contracts
sessions_collection = db.sessions
ledger_collection = db.ledger
