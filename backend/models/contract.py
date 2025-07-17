from motor.motor_asyncio import AsyncIOMotorCollection

class ContractModel:
    def __init__(self, collection: AsyncIOMotorCollection):
        self.collection = collection

    async def create_contract(self, contract_data: dict):
        return await self.collection.insert_one(contract_data)

    async def get_contract(self, contract_id):
        return await self.collection.find_one({"_id": contract_id})
