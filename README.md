# Smart-Contract-Based Door Access Control

A small IoT proof of concept that compares two ways of deciding whether a badge can open a door:

| Door | Access control | How it decides |
|---|---|---|
| **Door 1** | Ethereum smart contract | `AccessControl.sol` stores authorized badges on-chain; only the contract admin can authorize or revoke them |
| **Door 2** | Local hash list | Badge IDs are SHA-256 hashed and checked against a list in the app |

Both doors also require the door sensor to report `ok`, so a faulty sensor fails closed.

## Stack

- **Solidity 0.8.19** contract, compiled at startup with `py-solc-x`
- **web3.py** against a local **Ganache** chain
- **Flask** web interface to simulate badge scans

## How it works

1. On startup, the app compiles `contract/AccessControl.sol`, deploys it to Ganache from the first account (which becomes the admin) and saves the ABI to `abi/AccessControl.json`.
2. The web page sends `POST /check` with a badge ID, the door, and the sensor state.
3. Door 1 calls `checkAccess(badgeId, sensorOK)` on the contract; Door 2 checks the badge hash locally.
4. The response is `{"access": "granted" | "denied", "door": "..."}`.

## Run it

1. Start [Ganache](https://archive.trufflesuite.com/ganache/) on `http://127.0.0.1:7545`.
2. Install the dependencies and start the app:

```bash
pip install -r requirements.txt
python app.py
```

3. Open http://127.0.0.1:5000 and try badges `badge123` / `badge456` on Door 1, or `badge789` / `badge101` on Door 2.

> Demo only: the badge IDs are hard-coded for testing.
