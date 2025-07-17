from models.user_model import UserModel
from utils.auth import get_password_hash

class UserService:
    def __init__(self, db):
        self.model = UserModel(db.users)

    async def register_user(self, user_data):
        password = user_data.pop("password", None)
        if not password:
            raise ValueError("Password is required for user registration.")
        # Check for unique email
        if await self.model.collection.find_one({"email": user_data["email"]}):
            raise ValueError("Email already exists.")
        # Check for unique phone
        if await self.model.collection.find_one({"phone": user_data["phone"]}):
            raise ValueError("Phone already exists.")
        user_data["password"] = await get_password_hash(password)
        return await self.model.create_user(user_data)

    async def find_by_email(self, email):
        return await self.model.collection.find_one({"email": email})
