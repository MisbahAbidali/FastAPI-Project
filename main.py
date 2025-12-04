from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict

app = FastAPI()

# In-memory user storage
# In a real application, this would be a database
users_db: Dict[str, Dict] = {
    "john_doe": {"name": "John Doe", "pin_number": "1234", "bank_balance": 1000.0},
    "jane_smith": {"name": "Jane Smith", "pin_number": "5678", "bank_balance": 500.0},
}

class UserAuth(BaseModel):
    name: str
    pin_number: str

class Deposit(BaseModel):
    name: str
    pin_number: str
    amount: float

class BankTransfer(BaseModel):
    source_account_name: str
    source_account_pin: str
    destination_account_name: str
    amount: float

@app.post("/authenticate")
async def authenticate_user(user_auth: UserAuth):
    if user_auth.name in users_db and users_db[user_auth.name]["pin_number"] == user_auth.pin_number:
        return {"message": "Authentication successful", "user": user_auth.name}
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.post("/deposit")
async def deposit_funds(deposit: Deposit):
    if deposit.name not in users_db or users_db[deposit.name]["pin_number"] != deposit.pin_number:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if deposit.amount <= 0:
        raise HTTPException(status_code=400, detail="Deposit amount must be positive")
    
    users_db[deposit.name]["bank_balance"] += deposit.amount
    return {"message": "Deposit successful", "new_balance": users_db[deposit.name]["bank_balance"]}

@app.post("/bank-transfer")
async def bank_transfer(transfer: BankTransfer):
    # Authenticate source account
    if transfer.source_account_name not in users_db or \
       users_db[transfer.source_account_name]["pin_number"] != transfer.source_account_pin:
        raise HTTPException(status_code=401, detail="Invalid source account credentials")

    # Check if destination account exists
    if transfer.destination_account_name not in users_db:
        raise HTTPException(status_code=404, detail="Destination account not found")

    # Prevent transfer to self
    if transfer.source_account_name == transfer.destination_account_name:
        raise HTTPException(status_code=400, detail="Cannot transfer to the same account")

    # Check for positive transfer amount
    if transfer.amount <= 0:
        raise HTTPException(status_code=400, detail="Transfer amount must be positive")

    # Check for sufficient balance
    if users_db[transfer.source_account_name]["bank_balance"] < transfer.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")

    # Perform the transfer
    users_db[transfer.source_account_name]["bank_balance"] -= transfer.amount
    users_db[transfer.destination_account_name]["bank_balance"] += transfer.amount

    return {
        "message": "Bank transfer successful",
        "source_account_new_balance": users_db[transfer.source_account_name]["bank_balance"],
        "destination_account_new_balance": users_db[transfer.destination_account_name]["bank_balance"],
    }