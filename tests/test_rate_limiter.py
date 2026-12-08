import pytest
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