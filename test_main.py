from fastapi.testclient import TestClient
from main import app, users_db

client = TestClient(app)

# Test /authenticate endpoint
def test_authenticate_success():
    response = client.post("/authenticate", json={"name": "john_doe", "pin_number": "1234"})
    assert response.status_code == 200
    assert response.json() == {"message": "Authentication successful", "user": "john_doe"}

def test_authenticate_invalid_credentials():
    response = client.post("/authenticate", json={"name": "john_doe", "pin_number": "9999"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}

def test_authenticate_user_not_found():
    response = client.post("/authenticate", json={"name": "non_existent_user", "pin_number": "1234"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}

# Test /deposit endpoint
def test_deposit_success():
    # Store initial balance to verify deposit
    initial_balance = users_db["john_doe"]["bank_balance"]
    deposit_amount = 100.0
    response = client.post("/deposit", json={"name": "john_doe", "pin_number": "1234", "amount": deposit_amount})
    assert response.status_code == 200
    assert response.json() == {"message": "Deposit successful", "new_balance": initial_balance + deposit_amount}
    # Verify balance in db
    assert users_db["john_doe"]["bank_balance"] == initial_balance + deposit_amount

def test_deposit_invalid_credentials():
    response = client.post("/deposit", json={"name": "john_doe", "pin_number": "9999", "amount": 100.0})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}

def test_deposit_negative_amount():
    response = client.post("/deposit", json={"name": "john_doe", "pin_number": "1234", "amount": -50.0})
    assert response.status_code == 400
    assert response.json() == {"detail": "Deposit amount must be positive"}

def test_deposit_zero_amount():
    response = client.post("/deposit", json={"name": "john_doe", "pin_number": "1234", "amount": 0.0})
    assert response.status_code == 400
    assert response.json() == {"detail": "Deposit amount must be positive"}

# Test /bank-transfer endpoint
def test_bank_transfer_success():
    initial_john_balance = users_db["john_doe"]["bank_balance"]
    initial_jane_balance = users_db["jane_smith"]["bank_balance"]
    transfer_amount = 50.0

    response = client.post("/bank-transfer", json={
        "source_account_name": "john_doe",
        "source_account_pin": "1234",
        "destination_account_name": "jane_smith",
        "amount": transfer_amount
    })
    assert response.status_code == 200
    assert response.json() == {
        "message": "Bank transfer successful",
        "source_account_new_balance": initial_john_balance - transfer_amount,
        "destination_account_new_balance": initial_jane_balance + transfer_amount,
    }
    # Verify balances in db
    assert users_db["john_doe"]["bank_balance"] == initial_john_balance - transfer_amount
    assert users_db["jane_smith"]["bank_balance"] == initial_jane_balance + transfer_amount

def test_bank_transfer_invalid_source_credentials():
    response = client.post("/bank-transfer", json={
        "source_account_name": "john_doe",
        "source_account_pin": "9999",
        "destination_account_name": "jane_smith",
        "amount": 50.0
    })
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid source account credentials"}

def test_bank_transfer_destination_not_found():
    response = client.post("/bank-transfer", json={
        "source_account_name": "john_doe",
        "source_account_pin": "1234",
        "destination_account_name": "non_existent_user",
        "amount": 50.0
    })
    assert response.status_code == 404
    assert response.json() == {"detail": "Destination account not found"}

def test_bank_transfer_to_self():
    response = client.post("/bank-transfer", json={
        "source_account_name": "john_doe",
        "source_account_pin": "1234",
        "destination_account_name": "john_doe",
        "amount": 50.0
    })
    assert response.status_code == 400
    assert response.json() == {"detail": "Cannot transfer to the same account"}

def test_bank_transfer_insufficient_balance():
    response = client.post("/bank-transfer", json={
        "source_account_name": "john_doe",
        "source_account_pin": "1234",
        "destination_account_name": "jane_smith",
        "amount": 5000.0 # More than john_doe's balance
    })
    assert response.status_code == 400
    assert response.json() == {"detail": "Insufficient balance"}

def test_bank_transfer_negative_amount():
    response = client.post("/bank-transfer", json={
        "source_account_name": "john_doe",
        "source_account_pin": "1234",
        "destination_account_name": "jane_smith",
        "amount": -50.0
    })
    assert response.status_code == 400
    assert response.json() == {"detail": "Transfer amount must be positive"}

def test_bank_transfer_zero_amount():
    response = client.post("/bank-transfer", json={
        "source_account_name": "john_doe",
        "source_account_pin": "1234",
        "destination_account_name": "jane_smith",
        "amount": 0.0
    })
    assert response.status_code == 400
    assert response.json() == {"detail": "Transfer amount must be positive"}

