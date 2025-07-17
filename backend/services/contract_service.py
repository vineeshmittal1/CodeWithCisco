from models.contract import ContractModel

class ContractService:
    def __init__(self, db):
        self.model = ContractModel(db.contracts)

    async def create_contract(self, contract_data):
        return await self.model.create_contract(contract_data)

    async def get_contract(self, contract_id):
        return await self.model.get_contract(contract_id)
