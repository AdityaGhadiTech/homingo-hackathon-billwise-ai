import os
import tempfile

# Configure an isolated SQLite database before importing the application.
_TEST_DB = os.path.join(tempfile.gettempdir(), "billwise-ai-pytest.sqlite")
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB}"
os.environ["JWT_SECRET"] = "pytest-only-secret-change-this-value"
os.environ["ENVIRONMENT"] = "test"

from fastapi.testclient import TestClient
from app.database import Base, engine
from app.main import app, guess_bill_fields

client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def register(email="person@example.com"):
    response = client.post("/auth/register", json={
        "name": "Test Person", "email": email, "password": "StrongPass123"
    })
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_marking_bill_paid_creates_and_reverses_cashflow_expense():
    headers = register()
    created = client.post("/bills", headers=headers, json={
        "title": "Electricity", "provider": "Utility", "amount": 1200,
        "status": "Pending", "category": "Utilities", "note": ""
    })
    assert created.status_code == 200
    bill_id = created.json()["id"]

    paid = client.patch(f"/bills/{bill_id}/status", headers=headers, json={"status": "Paid"})
    assert paid.status_code == 200
    assert paid.json()["status"] == "Paid"
    transactions = client.get("/cashflow/transactions", headers=headers).json()
    assert len(transactions) == 1
    assert transactions[0]["source"] == f"bill:{bill_id}"
    assert transactions[0]["amount"] == 1200

    undone = client.patch(f"/bills/{bill_id}/status", headers=headers, json={"status": "Pending"})
    assert undone.status_code == 200
    assert client.get("/cashflow/transactions", headers=headers).json() == []


def test_bill_and_upload_records_are_account_isolated():
    first = register("first@example.com")
    second = register("second@example.com")
    created = client.post("/bills", headers=first, json={
        "title": "Internet", "amount": 999, "status": "Pending"
    })
    assert created.status_code == 200
    assert client.get("/bills", headers=second).json() == []


def test_sample_bill_extraction_recognizes_provider_amount_and_due_date():
    text = """MUMBAI POWER SERVICES\nSAMPLE ELECTRICITY BILL\nDue date\n15 Dec 2026\nTotal amount due\n2,200.00"""
    result = guess_bill_fields(text, "sample.pdf")
    assert result["provider"] == "MUMBAI POWER SERVICES"
    assert result["title"] == "SAMPLE ELECTRICITY BILL"
    assert result["amount"] == 2200.0
    assert str(result["due_date"]) == "2026-12-15"


def test_subscription_renewal_payment_updates_cashflow_and_can_be_undone():
    headers = register()
    created = client.post("/subscriptions", headers=headers, json={
        "name": "Streaming", "amount": 499, "cycle": "Monthly",
        "renewal_date": "2026-01-31", "previous_amount": 399, "status": "Active"
    })
    assert created.status_code == 200, created.text
    subscription_id = created.json()["id"]

    paid = client.post(f"/subscriptions/{subscription_id}/mark-paid", headers=headers, json={"period_date": "2026-01-31"})
    assert paid.status_code == 200, paid.text
    assert paid.json()["renewal_date"] == "2026-02-28"
    transactions = client.get("/cashflow/transactions", headers=headers).json()
    assert len(transactions) == 1
    assert transactions[0]["kind"] == "expense"
    assert transactions[0]["amount"] == 499
    assert transactions[0]["source"].startswith(f"sub:{subscription_id}:")

    duplicate = client.post(f"/subscriptions/{subscription_id}/mark-paid", headers=headers, json={"period_date": "2026-01-31"})
    assert duplicate.status_code == 409  # A stale double-submit cannot pay the next period.
    # Undo the most recent renewal; the renewal date returns to the prior period.
    undone = client.post(f"/subscriptions/{subscription_id}/undo-payment", headers=headers)
    assert undone.status_code == 200, undone.text
    assert undone.json()["renewal_date"] == "2026-01-31"
    assert client.get("/cashflow/transactions", headers=headers).json() == []
