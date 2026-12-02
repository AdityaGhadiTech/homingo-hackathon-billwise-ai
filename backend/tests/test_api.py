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


def test_agent_endpoint_requires_authentication():
    response = client.post('/agent/chat', json={'messages': [{'role': 'user', 'content': 'Show my bills'}]})
    assert response.status_code == 401


def test_agent_read_tools_are_scoped_to_authenticated_user():
    from app.agent import _run_tool
    from app.database import SessionLocal
    first = register('agent-first@example.com')
    second = register('agent-second@example.com')
    client.post('/bills', headers=first, json={'title': 'Private bill', 'amount': 321, 'status': 'Pending'})
    # Resolve authenticated identities using the API, then exercise the exact tool implementation.
    first_user = client.get('/auth/me', headers=first).json()
    second_user = client.get('/auth/me', headers=second).json()
    from app.models import User
    db = SessionLocal()
    try:
        u1 = db.query(User).filter(User.id == first_user['id']).first()
        u2 = db.query(User).filter(User.id == second_user['id']).first()
        assert any(x['title'] == 'Private bill' for x in _run_tool('list_bills', {}, db, u1))
        assert not any(x['title'] == 'Private bill' for x in _run_tool('list_bills', {}, db, u2))
    finally:
        db.close()


def test_agent_reports_missing_provider_as_service_unavailable(monkeypatch):
    headers = register('agent-config@example.com')
    monkeypatch.setenv('OPENAI_API_KEY', '')
    monkeypatch.setenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
    response = client.post('/agent/chat', headers=headers, json={
        'messages': [{'role': 'user', 'content': 'Show my upcoming bills'}]
    })
    assert response.status_code == 503
    assert 'AI provider is not configured' in response.json()['detail']


def test_agent_requires_latest_message_to_be_user():
    headers = register('agent-validation@example.com')
    response = client.post('/agent/chat', headers=headers, json={
        'messages': [{'role': 'assistant', 'content': 'Pretend to do something'}]
    })
    assert response.status_code == 422


def test_agent_executes_a_tool_call_then_returns_llm_response(monkeypatch):
    import json
    from app import agent
    from app.database import SessionLocal
    from app.models import User
    headers = register('agent-tool-loop@example.com')
    client.post('/bills', headers=headers, json={'title': 'Electricity', 'amount': 321, 'status': 'Pending'})
    user_id = client.get('/auth/me', headers=headers).json()['id']
    monkeypatch.setenv('OPENAI_API_KEY', 'test-key')
    monkeypatch.setenv('OPENAI_BASE_URL', 'https://example.invalid/v1')
    monkeypatch.setenv('OPENAI_MODEL', 'test-model')
    responses = [
        {'choices': [{'message': {'role': 'assistant', 'tool_calls': [{'id': 'call_1', 'type': 'function', 'function': {'name': 'list_bills', 'arguments': '{"status":"pending"}'}}]}}]},
        {'choices': [{'message': {'role': 'assistant', 'content': 'Your pending electricity bill is ₹321.'}}]},
    ]
    class FakeResponse:
        def __init__(self, payload): self.payload = payload
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def read(self): return json.dumps(self.payload).encode()
    def fake_urlopen(*args, **kwargs): return FakeResponse(responses.pop(0))
    monkeypatch.setattr(agent, 'urlopen', fake_urlopen)
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        result = agent.chat_with_agent([{'role': 'user', 'content': 'What bills are pending?'}], db, user)
        assert result['reply'] == 'Your pending electricity bill is ₹321.'
        assert result['tools_used'] == ['list_bills']
        assert result['model'] == 'test-model'
    finally:
        db.close()


def test_recovery_records_are_persisted_and_account_scoped():
    first = register("recovery-first@example.com")
    second = register("recovery-second@example.com")
    created = client.post("/recoveries", headers=first, json={
        "title": "Internet deposit", "kind": "Deposit", "amount": 1500,
        "expected_date": "2026-12-20", "status": "Pending", "note": "Provider follow-up"
    })
    assert created.status_code == 200, created.text
    item_id = created.json()["id"]
    assert len(client.get("/recoveries", headers=first).json()) == 1
    assert client.get("/recoveries", headers=second).json() == []
    received = client.patch(f"/recoveries/{item_id}/status", headers=first, json={"status": "Received"})
    assert received.status_code == 200
    assert received.json()["received_date"] is not None
    cashflow = client.get("/cashflow/transactions", headers=first).json()
    assert len(cashflow) == 1 and cashflow[0]["kind"] == "income" and cashflow[0]["amount"] == 1500
    assert client.delete(f"/cashflow/transactions/{cashflow[0]['id']}", headers=first).status_code == 409
    pending_again = client.patch(f"/recoveries/{item_id}/status", headers=first, json={"status": "Pending"})
    assert pending_again.status_code == 200
    assert client.get("/cashflow/transactions", headers=first).json() == []
    assert client.patch(f"/recoveries/{item_id}/status", headers=second, json={"status": "Cancelled"}).status_code == 404


def test_approval_requests_require_pending_state_and_are_account_scoped():
    first = register("approval-first@example.com")
    second = register("approval-second@example.com")
    created = client.post("/approvals", headers=first, json={
        "title": "Review electricity payment", "description": "Please review before any external payment.",
        "action_type": "Payment", "amount": 2200
    })
    assert created.status_code == 200, created.text
    item_id = created.json()["id"]
    assert len(client.get("/approvals", headers=first).json()) == 1
    assert client.get("/approvals", headers=second).json() == []
    decided = client.patch(f"/approvals/{item_id}/decision", headers=first, json={"status": "Approved", "decision_note": "Reviewed"})
    assert decided.status_code == 200
    assert decided.json()["status"] == "Approved"
    assert client.patch(f"/approvals/{item_id}/decision", headers=first, json={"status": "Rejected"}).status_code == 409
    assert client.patch(f"/approvals/{item_id}/decision", headers=second, json={"status": "Rejected"}).status_code == 404


def test_agent_language_preference_is_included_in_system_prompt(monkeypatch):
    import json
    from app import agent
    from app.database import SessionLocal
    from app.models import User
    headers = register("language-pref@example.com")
    user_id = client.get("/auth/me", headers=headers).json()["id"]
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://example.invalid/v1")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    captured = {}
    class FakeResponse:
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def read(self): return json.dumps({"choices":[{"message":{"role":"assistant","content":"Theek hai!"}}]}).encode()
    def fake_urlopen(req, **kwargs):
        captured.update(json.loads(req.data.decode()))
        return FakeResponse()
    monkeypatch.setattr(agent, "urlopen", fake_urlopen)
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        result = agent.chat_with_agent([{"role":"user","content":"Mera bill kab due hai?"}], db, user, language="hinglish")
        assert result["reply"] == "Theek hai!"
        assert "natural Hinglish" in captured["messages"][0]["content"]
    finally:
        db.close()
