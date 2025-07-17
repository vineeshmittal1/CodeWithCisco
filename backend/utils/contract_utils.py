import os
import json
import logging
from web3 import Web3
from dotenv import load_dotenv


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
load_dotenv()

# Use Sepolia testnet URL from .env
SEPOLIA_URL = os.getenv("SEPOLIA_URL")
PRIVATE_KEY = os.getenv("ETH_PRIVATE_KEY")
ACCOUNT_ADDRESS = os.getenv("ETH_ACCOUNT_ADDRESS")

w3 = Web3(Web3.HTTPProvider(SEPOLIA_URL))

def load_contract():
    logger.info("Loading contract ABI and bytecode from contracts/ServiceContract.json")
    with open("contracts/ServiceContract.json") as f:
        contract_json = json.load(f)
    abi = contract_json["abi"]
    bytecode = contract_json["bytecode"]
    logger.info("Contract ABI and bytecode loaded successfully")
    return abi, bytecode

def deploy_contract(contract_id, agents):
    logger.info(f"Deploying contract for contract_id: {contract_id} with agents: {agents}")
    abi, bytecode = load_contract()
    try:
        contract = w3.eth.contract(abi=abi, bytecode=bytecode)
        logger.info("Building transaction for contract deployment")
        tx = contract.constructor(contract_id).build_transaction({
            "from": ACCOUNT_ADDRESS,
            "nonce": w3.eth.get_transaction_count(ACCOUNT_ADDRESS),
            # Lower gas and gasPrice for Sepolia testnet to allow multiple deployments with 0.05 ETH
            "gas": 3000000,  # Lowered from 3000000; adjust if needed
            "gasPrice": w3.to_wei("2", "gwei"),  # Lowered from 20 to 2 gwei
        })
        logger.info("Signing transaction")
        signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
        logger.info("Sending raw transaction to Sepolia network")
        tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        logger.info(f"Transaction sent. Hash: {tx_hash.hex()}")
        logger.info("Waiting for transaction receipt...")
        tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        contract_address = tx_receipt.contractAddress
        logger.info(f"Contract deployed at address: {contract_address}")
        return contract_address
    except Exception as e:
        logger.error(f"Error during contract deployment: {e}")
        raise

def get_contract_instance(address):
    logger.info(f"Getting contract instance for address: {address}")
    abi, _ = load_contract()
    return w3.eth.contract(address=address, abi=abi)
