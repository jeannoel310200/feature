import uuid

from app.core.config import get_settings

settings=get_settings()

from fastapi.testclient import TestClient

def _register(client: TestClient, suffix: str | None = None) -> dict:
    s = suffix or uuid.uuid4().hex[:8]
    response = client.post(
        f"{settings.app_prefix}/register/user_register",
        json={
            "register_first_name": "Jean",
            "register_last_name": "Dupont",
            "register_email": f"u_{s}@x.com",
            "register_password": "pass123",
        },
    )
    return response

def test_register(client: TestClient):
    res = _register(client)
    assert res.status_code == 201
    body = res.json()
    assert body["first_name"] == "Jean"
    assert body["last_name"] == "Dupont"
    assert body["role"] == "user"
    assert "hashed_password" not in body
