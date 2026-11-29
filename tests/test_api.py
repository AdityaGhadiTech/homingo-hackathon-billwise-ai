import io
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


@pytest.fixture()
def client(tmp_path):
    # Isolated in-memory DB shared across TestClient's worker thread.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def register(client, email="one@example.com", name="User One"):
    response = client.post("/auth/register", json={
        "name": name, "email": email, "password": "StrongPass123!"
    })
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_registration_duplicate_and_login(client):
    headers = register(client)
    assert client.post("/auth/register", json={
        "name": "User One", "email": "one@example.com", "password": "StrongPass123!"
    }).status_code == 409
    login = client.post("/auth/login", json={
        "email": "one@example.com", "password": "StrongPass123!"
    })
    assert login.status_code == 200
    assert "access_token" in login.json()
    assert client.get("/auth/me", headers=headers).status_code == 200


def test_protected_endpoint_requires_token(client):
    assert client.get("/bills").status_code == 401


def test_bill_create_and_list(client):
    headers = register(client)
    response = client.post("/bills", headers=headers, json={
        "title": "Electricity", "provider": "Sample Power", "amount": 1250,
        "due_date": "2026-12-15", "status": "Pending", "category": "Utilities"
    })
    assert response.status_code == 200, response.text
    assert response.json()["title"] == "Electricity"
    listed = client.get("/bills", headers=headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_subscription_create_and_insights(client):
    headers = register(client)
    payload = {
        "name": "StreamPlus", "amount": 699, "cycle": "Monthly",
        "renewal_date": "2026-12-10", "previous_amount": 499, "status": "Active"
    }
    assert client.post("/subscriptions", headers=headers, json=payload).status_code == 200
    assert client.post("/subscriptions", headers=headers, json=payload).status_code == 200
    insights = client.get("/insights", headers=headers)
    assert insights.status_code == 200
    kinds = {item["type"] for item in insights.json()}
    assert "price_hike" in kinds
    assert "duplicate" in kinds


def test_dashboard_aggregates_user_records(client):
    headers = register(client)
    client.post("/bills", headers=headers, json={
        "title": "Internet", "amount": 800, "due_date": "2026-12-20", "status": "Pending"
    })
    client.post("/subscriptions", headers=headers, json={
        "name": "Music", "amount": 100, "cycle": "Monthly", "status": "Active"
    })
    data = client.get("/dashboard", headers=headers).json()
    assert data["pending_count"] == 1
    assert data["active_subscriptions"] == 1


def test_upload_text_file_and_list(client):
    headers = register(client)
    response = client.post(
        "/uploads", headers=headers,
        files={"file": ("sample.txt", io.BytesIO(b"Bill amount INR 500 due 2026-12-15"), "text/plain")},
    )
    assert response.status_code == 200, response.text
    assert response.json()["review_status"] == "Ready to review"
    listed = client.get("/uploads", headers=headers)
    assert listed.status_code == 200
    assert listed.json()[0]["filename"] == "sample.txt"


def test_upload_rejects_unsupported_extension(client):
    headers = register(client)
    response = client.post(
        "/uploads", headers=headers,
        files={"file": ("malware.exe", io.BytesIO(b"nope"), "application/octet-stream")},
    )
    assert response.status_code == 415


def test_user_data_isolation(client):
    user_a = register(client, "a@example.com", "User A")
    user_b = register(client, "b@example.com", "User B")
    client.post("/bills", headers=user_a, json={"title": "Private bill", "amount": 50})
    assert client.get("/bills", headers=user_a).json()[0]["title"] == "Private bill"
    assert client.get("/bills", headers=user_b).json() == []
