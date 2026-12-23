
import json
import os
from pathlib import Path

from web3 import Web3


BASE_DIR = Path(__file__).resolve().parent
DEPLOYMENT_FILE = BASE_DIR / "deployment.json"
CONTRACT_ARTIFACT_FILE = BASE_DIR / "AccessControl.json"


class BlockchainService:
    """Handles communication between SecureVault and the blockchain."""

    def __init__(self):
        self.rpc_url = os.getenv(
            "BLOCKCHAIN_RPC_URL",
            "http://127.0.0.1:7545"
        )

        self.web3 = Web3(Web3.HTTPProvider(self.rpc_url))
        self.contract = None
        self.contract_address = None
        self.connected = False

        self.connect()

    def connect(self):
        """Connect to the blockchain network."""

        try:
            self.connected = self.web3.is_connected()

            if not self.connected:
                print("Blockchain connection failed.")
                return False

            print("Connected to blockchain network.")

            self.load_contract()
            return True

        except Exception as error:
            self.connected = False
            print(f"Blockchain connection error: {error}")
            return False

    def load_contract(self):
        """Load the deployed smart contract."""

        if not DEPLOYMENT_FILE.exists():
            print("Deployment file not found. Deploy the contract first.")
            return False

        if not CONTRACT_ARTIFACT_FILE.exists():
            print("Contract artifact not found. Compile AccessControl.sol first.")
            return False

        try:
            with open(DEPLOYMENT_FILE, "r", encoding="utf-8") as file:
                deployment_data = json.load(file)

            with open(CONTRACT_ARTIFACT_FILE, "r", encoding="utf-8") as file:
                artifact_data = json.load(file)

            self.contract_address = deployment_data.get("contract_address")
            contract_abi = artifact_data.get("abi")

            if not self.contract_address or not contract_abi:
                print("Contract deployment information is incomplete.")
                return False

            self.contract_address = Web3.to_checksum_address(
                self.contract_address
            )

            self.contract = self.web3.eth.contract(
                address=self.contract_address,
                abi=contract_abi
            )

            print("Smart contract loaded successfully.")
            return True

        except (OSError, json.JSONDecodeError, ValueError, TypeError) as error:
            print(f"Unable to load smart contract: {error}")
            return False

    def get_network_status(self):
        """Return the current blockchain connection status."""

        try:
            connected = self.web3.is_connected()

            return {
                "connected": connected,
                "network_id": (
                    self.web3.eth.chain_id if connected else None
                ),
                "latest_block": (
                    self.web3.eth.block_number if connected else None
                ),
                "contract_loaded": self.contract is not None,
                "contract_address": self.contract_address
            }

        except Exception as error:
            return {
                "connected": False,
                "contract_loaded": False,
                "error": str(error)
            }

    def get_account_balance(self, address):
        """Read the balance of a blockchain account."""

        if not self.web3.is_connected():
            raise ConnectionError("Blockchain network is unavailable.")

        checksum_address = Web3.to_checksum_address(address)
        balance_wei = self.web3.eth.get_balance(checksum_address)

        return float(self.web3.from_wei(balance_wei, "ether"))

    def get_latest_block(self):
        """Return information about the latest block."""

        if not self.web3.is_connected():
            raise ConnectionError("Blockchain network is unavailable.")

        block = self.web3.eth.get_block("latest")

        return {
            "block_number": block["number"],
            "block_hash": block["hash"].hex(),
            "timestamp": block["timestamp"],
            "transaction_count": len(block["transactions"])
        }

    def get_transaction(self, transaction_hash):
        """Look up a transaction using its transaction hash."""

        if not self.web3.is_connected():
            raise ConnectionError("Blockchain network is unavailable.")

        transaction = self.web3.eth.get_transaction(transaction_hash)

        return {
            "hash": transaction["hash"].hex(),
            "from": transaction["from"],
            "to": transaction["to"],
            "value": float(
                self.web3.from_wei(transaction["value"], "ether")
            ),
            "block_number": transaction["blockNumber"]
        }

    def get_contract(self):
        """Return the loaded smart contract."""

        if self.contract is None:
            raise RuntimeError(
                "Smart contract is not loaded. Check the deployment files."
            )

        return self.contract


blockchain_service = BlockchainService()
