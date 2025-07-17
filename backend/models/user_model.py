class UserModel:
    def __init__(self, collection):
        self.collection = collection

    async def create_user(self, user_data: dict):
        return await self.collection.insert_one(user_data)
