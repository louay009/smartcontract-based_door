from flask import Flask, render_template, request, jsonify
from web3 import Web3
import json
import datetime
import hashlib
import logging
import os
from solcx import compile_source, install_solc

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Load contract source code
with open("contract/AccessControl.sol", "r") as file:
    source_code = file.read()

# Connect to Ganache
try:
    w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))
    if not w3.is_connected():
        logger.error("Failed to connect to Ganache")
    else:
        logger.info("Connected to Ganache successfully")
except Exception as e:
    logger.error(f"Error connecting to Ganache: {str(e)}")
    raise

# Get the first account to deploy from
account = w3.eth.accounts[0]
logger.info(f"Deploying from account: {account}")

# Install a specific Solidity version
install_solc('0.8.19')

# Compile the source code
compiled_sol = compile_source(
    source_code,
    output_values=['abi', 'bin'],
    solc_version='0.8.19'
)

# Extract contract data
contract_id, contract_interface = compiled_sol.popitem()
bytecode = contract_interface['bin']
abi = contract_interface['abi']

# Save ABI to file
os.makedirs('abi', exist_ok=True)
with open('abi/AccessControl.json', 'w') as f:
    json.dump(abi, f)

# Deploy contract
AccessControl = w3.eth.contract(abi=abi, bytecode=bytecode)
tx_hash = AccessControl.constructor().transact({'from': account, 'gas': 3000000})
logger.info(f"Transaction hash: {tx_hash.hex()}")

# Wait for transaction to be mined
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
contract_address = tx_receipt.contractAddress
logger.info(f"Contract deployed at: {contract_address}")

# Test the contract
contract_instance = w3.eth.contract(address=contract_address, abi=abi)
admin = contract_instance.functions.admin().call()
logger.info(f"Contract admin: {admin}")
logger.info(f"Admin matches deployer: {admin.lower() == account.lower()}")

# Test badge authorization
badge123_auth = contract_instance.functions.checkAccess("badge123", True).call()
logger.info(f"badge123 authorized at noon with working sensor: {badge123_auth}")

# Simple encryption for Door 2
# These would typically be stored securely, not in code
AUTHORIZED_HASHES = {
    hashlib.sha256("badge789".encode()).hexdigest(): True,
    hashlib.sha256("badge101".encode()).hexdigest(): True
}

def check_door2_access(badge_id, sensor_ok):
    """Simple encrypted access control for Door 2"""
    badge_hash = hashlib.sha256(badge_id.encode()).hexdigest()
    logger.info(f"Door 2 - Badge hash: {badge_hash[:10]}...")
    
    if badge_hash not in AUTHORIZED_HASHES:
        logger.info("Door 2 - Badge not authorized")
        return False
    
    # Time restriction removed
        
    if not sensor_ok:
        logger.info("Door 2 - Sensor failure")
        return False
        
    logger.info("Door 2 - Access granted")
    return True

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/check", methods=["POST"])
def check_access():
    data = request.json
    badge_id = data.get("badge")
    door_id = data.get("door", "door1")  # Default to door1
    sensor_ok = data.get("sensor") == "ok"
    current_hour = datetime.datetime.now().hour
    
    logger.info(f"Access request - Door: {door_id}, Badge: {badge_id}, Hour: {current_hour}, Sensor: {sensor_ok}")
    
    try:
        if door_id == "door1":
            # Door 1: Blockchain access control
            logger.info("Using blockchain access control for Door 1")
            access = contract_instance.functions.checkAccess(badge_id, sensor_ok).call()
            logger.info(f"Door 1 access result: {'granted' if access else 'denied'}")
        else:
            # Door 2: Simple encryption
            logger.info("Using encrypted access control for Door 2")
            access = check_door2_access(badge_id, sensor_ok)
            
        return jsonify({"access": "granted" if access else "denied", "door": door_id})
    except Exception as e:
        logger.error(f"Error checking access: {str(e)}")
        return jsonify({"error": str(e), "door": door_id}), 400

if __name__ == "__main__":
    app.run(debug=True)