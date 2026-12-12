
import pytest
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

from app.rate_limiter import check_rate_limit, redis_client

@pytest.fixture
def clean_redis():
    client_id = "pytest_client"

    redis_client.delete(f"rate_limit:{client_id}")

    yield client_id

    redis_client.delete(f"rate_limit:{client_id}")

def test_rate_limit(clean_redis):
    client_id = clean_redis

    # First 3 requests should be allowed
    for i in range(3):
        result = check_rate_limit(client_id, 3, 60)
        assert result["allowed"] is True

    # Fourth request should be blocked
    result = check_rate_limit(client_id, 3, 60)

    assert result["allowed"] is False
    assert result["remaining"] == 0

def test_concurrent_rate_limit():
    client_id = f"concurrent_test_{uuid4().hex}"
    redis_key = f"rate_limit:{client_id}"

    rate_limit = 20
    total_requests = 100

    try:
        with ThreadPoolExecutor(max_workers=100) as executor:
            results = list(
                executor.map(
                    lambda _: check_rate_limit(client_id, rate_limit, 60),
                    range(total_requests)
                )
            )

        allowed = sum(1 for result in results if result["allowed"])
        blocked = sum(1 for result in results if not result["allowed"])

        assert allowed == 20
        assert blocked == 80

    finally:
        redis_client.delete(redis_key)