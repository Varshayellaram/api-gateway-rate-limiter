
import pytest
from uuid import uuid4
from fastapi.testclient import TestClient

from app.main import app
from app.database import db
from app.security import generate_api_key, hash_api_key
from app.rate_limiter import redis_client
from unittest.mock import patch
import redis


client = TestClient(app)
api_keys_collection = db["api_keys"]


@pytest.fixture
def test_api_key():
    api_key = generate_api_key()
    client_id = f"pytest_{uuid4().hex}"

    api_keys_collection.insert_one({
        "client_id": client_id,
        "client_name": "Pytest Client",
        "key_hash": hash_api_key(api_key),
        "rate_limit": 1,
        "window_seconds": 60,
        "is_active": True
    })

    yield api_key, client_id

    api_keys_collection.delete_one({
        "client_id": client_id
    })
    redis_client.delete(f"rate_limit:{client_id}")


def test_missing_api_key():
    response = client.get("/protected")

    assert response.status_code == 401


def test_invalid_api_key():
    response = client.get(
        "/protected",
        headers={"X-API-Key": "invalid_key"}
    )

    assert response.status_code == 401


def test_disabled_api_key(test_api_key):
    api_key, client_id = test_api_key

    api_keys_collection.update_one(
        {"client_id": client_id},
        {"$set": {"is_active": False}}
    )

    response = client.get(
        "/protected",
        headers={"X-API-Key": api_key}
    )

    assert response.status_code == 403


def test_valid_api_key(test_api_key):
    api_key, client_id = test_api_key

    response = client.get(
        "/protected",
        headers={"X-API-Key": api_key}
    )

    assert response.status_code == 200


def test_rate_limit_exceeded(test_api_key):
    api_key, client_id = test_api_key
    headers = {"X-API-Key": api_key}

    first_response = client.get("/protected", headers=headers)
    second_response = client.get("/protected", headers=headers)

    assert first_response.status_code == 200
    assert second_response.status_code == 429
    assert second_response.headers["X-RateLimit-Remaining"] == "0"


def test_redis_failure(test_api_key):
    api_key, client_id = test_api_key

    with patch(
        "app.main.check_rate_limit",
        side_effect=redis.ConnectionError("Redis unavailable")
    ):
        response = client.get(
            "/protected",
            headers={"X-API-Key": api_key}
        )

    assert response.status_code == 503
    assert response.json()["detail"] == "Rate limiting service unavailable"