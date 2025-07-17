class ContractModel:
    def __init__(self, collection):
        self.collection = collection

    async def create_contract(self, contract_data: dict):
        return await self.collection.insert_one(contract_data)
