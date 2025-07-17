import os
import json
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

GANACHE_URL = os.getenv("GANACHE_URL", "http://127.0.0.1:8545")
PRIVATE_KEY = os.getenv("ETH_PRIVATE_KEY")
ACCOUNT_ADDRESS = os.getenv("ETH_ACCOUNT_ADDRESS")

w3 = Web3(Web3.HTTPProvider(GANACHE_URL))

def load_contract():
    with open("contracts/ServiceContract.json") as f:
        contract_json = json.load(f)
    abi = contract_json["abi"]
    bytecode = contract_json["bytecode"]
    return abi, bytecode

def deploy_contract(contract_id, agents):
    abi, bytecode = load_contract()
    contract = w3.eth.contract(abi=abi, bytecode=bytecode)
    tx = contract.constructor(contract_id).build_transaction({
        "from": ACCOUNT_ADDRESS,
        "nonce": w3.eth.get_transaction_count(ACCOUNT_ADDRESS),
        "gas": 3000000,
        "gasPrice": w3.to_wei("20", "gwei"),
    })
    signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    contract_address = tx_receipt.contractAddress
    return contract_address

def get_contract_instance(address):
    abi, _ = load_contract()
    return w3.eth.contract(address=address, abi=abi)
