
import json
import os
import sys

from pathlib import Path
from web3 import Web3


BASE_DIR = Path(__file__).resolve().parent

CONTRACT_FILE = BASE_DIR / "AccessControl.sol"

ARTIFACT_FILE = BASE_DIR / "AccessControl.json"

DEPLOYMENT_FILE = BASE_DIR / "deployment.json"


def connect_blockchain():

    rpc_url = os.getenv(
        "BLOCKCHAIN_RPC_URL",
        "http://127.0.0.1:7545"
    )

    web3 = Web3(
        Web3.HTTPProvider(
            rpc_url,
            request_kwargs={"timeout": 30}
        )
    )

    if not web3.is_connected():
        raise ConnectionError(
            "Cannot connect to the local blockchain. "
            "Start Ganache and check the RPC URL."
        )

    return web3


def load_contract_artifact():

    if not ARTIFACT_FILE.exists():
        raise FileNotFoundError(
            "AccessControl.json was not found. "
            "Compile AccessControl.sol first."
        )

    with open(
        ARTIFACT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        artifact = json.load(file)

    abi = artifact.get("abi")
    bytecode = artifact.get("bytecode")

    if not abi or not bytecode:
        raise ValueError(
            "Contract ABI or bytecode is missing."
        )

    if bytecode.startswith("0x"):
        bytecode = bytecode[2:]

    if not bytecode:
        raise ValueError(
            "Contract bytecode is empty."
        )

    return abi, bytecode


def deploy_contract():

    web3 = connect_blockchain()

    abi, bytecode = load_contract_artifact()

    account = os.getenv(
        "BLOCKCHAIN_DEPLOYER_ADDRESS"
    )

    if not account:
        raise ValueError(
            "Set BLOCKCHAIN_DEPLOYER_ADDRESS first."
        )

    if not web3.is_address(account):
        raise ValueError(
            "Invalid blockchain deployer address."
        )

    account = web3.to_checksum_address(account)

    if web3.eth.get_balance(account) == 0:
        raise ValueError(
            "The deployment account has no test funds."
        )

    contract_factory = web3.eth.contract(
        abi=abi,
        bytecode=bytecode
    )

    transaction = contract_factory.constructor().build_transaction({
        "from": account,
        "nonce": web3.eth.get_transaction_count(account),
        "chainId": web3.eth.chain_id,
        "gas": 3000000,
        "gasPrice": web3.eth.gas_price
    })

    private_key = os.getenv(
        "BLOCKCHAIN_DEPLOYER_PRIVATE_KEY"
    )

    if not private_key:
        raise ValueError(
            "Set BLOCKCHAIN_DEPLOYER_PRIVATE_KEY first."
        )

    signed_transaction = web3.eth.account.sign_transaction(
        transaction,
        private_key=private_key
    )

    transaction_hash = web3.eth.send_raw_transaction(
        signed_transaction.raw_transaction
    )

    print(
        "Deployment transaction submitted:",
        transaction_hash.hex()
    )

    receipt = web3.eth.wait_for_transaction_receipt(
        transaction_hash,
        timeout=120
    )

    if receipt.status != 1:
        raise RuntimeError(
            "Smart contract deployment failed."
        )

    contract_address = receipt.contractAddress

    if not contract_address:
        raise RuntimeError(
            "Deployment receipt contains no contract address."
        )

    deployed_contract = web3.eth.contract(
        address=contract_address,
        abi=abi
    )

    deployment_information = {
        "network": "local-development",
        "chain_id": web3.eth.chain_id,
        "contract_name": "AccessControl",
        "contract_address": contract_address,
        "deployer_address": account,
        "transaction_hash": transaction_hash.hex(),
        "block_number": receipt.blockNumber,
        "deployment_status": "confirmed"
    }

    with open(
        DEPLOYMENT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            deployment_information,
            file,
            indent=4
        )

    print("\nSmart contract deployed successfully.")
    print("Contract address:", contract_address)
    print("Transaction hash:", transaction_hash.hex())
    print("Block number:", receipt.blockNumber)

    return deployed_contract


if __name__ == "__main__":

    try:
        deploy_contract()

    except Exception as error:
        print("\nDeployment error:", str(error))
        sys.exit(1)
