from web3 import Web3
import json
import os

class Web3Client:
    def __init__(self, provider_url="http://127.0.0.1:8545"):
        self.w3 = Web3(Web3.HTTPProvider(provider_url))
        self.contract = None
        self.account = None
        
        if self.w3.is_connected():
            self.w3.eth.default_account = self.w3.eth.accounts[0]
            self.account = self.w3.eth.accounts[0]
            self.deploy_contract()

    def deploy_contract(self):
        # Load Hardhat artifact
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        artifact_path = os.path.join(base_dir, "app", "blockchain", "artifacts", "app", "blockchain", "contracts", "PiracyLedger.sol", "PiracyLedger.json")
        
        if not os.path.exists(artifact_path):
            print(f"Warning: Hardhat artifact not found at {artifact_path}. Did you compile?")
            return
            
        with open(artifact_path, "r") as f:
            compiled_sol = json.load(f)
            
        abi = compiled_sol["abi"]
        bytecode = compiled_sol["bytecode"]
        
        # Deploy
        PiracyLedger = self.w3.eth.contract(abi=abi, bytecode=bytecode)
        tx_hash = PiracyLedger.constructor().transact({'from': self.account})
        tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        self.contract_address = tx_receipt.contractAddress
        self.contract = self.w3.eth.contract(address=self.contract_address, abi=abi)
        print(f"Contract deployed automatically to {self.contract_address}")

    def log_leak(self, video_id: int, user_id: int):
        if not self.w3.is_connected() or not self.contract: return None
        tx_hash = self.contract.functions.logLeak(video_id, user_id).transact({'from': self.account})
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return {"tx_hash": receipt.transactionHash.hex(), "block_number": receipt.blockNumber}
        
    def log_distribution(self, video_id: int, user_id: int, watermark_id: str):
        if not self.w3.is_connected() or not self.contract: return None
        tx_hash = self.contract.functions.logDistribution(video_id, user_id, watermark_id).transact({'from': self.account})
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return {"tx_hash": receipt.transactionHash.hex(), "block_number": receipt.blockNumber}

w3_client = Web3Client()
