from models.contract_model import ContractModel
from utils.contract_utils import deploy_contract

class ContractService:
    def __init__(self, db):
        self.model = ContractModel(db.contracts)

    async def create_contract(self, contract_data):
        # Deploy Solidity contract to testnet
        contract_id = contract_data.get("id") or contract_data.get("user_id") or "default_id"
        contract_address = deploy_contract(contract_id, contract_data.get("agents", []))
        contract_data["contract_address"] = contract_address
        contract_data["status"] = "active"
        return await self.model.create_contract(contract_data)

    async def get_contract(self, contract_id):
        return await self.model.get_contract(contract_id)
