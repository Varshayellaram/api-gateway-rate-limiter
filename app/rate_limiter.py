import redis

import os

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)

RATE_LIMIT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])

if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

return count
"""


def check_rate_limit(client_id, rate_limit, window_seconds):

    key = f"rate_limit:{client_id}"

    current_count = redis_client.eval(
        RATE_LIMIT_SCRIPT,
        1,
        key,
        window_seconds
    )

    remaining = max(0, rate_limit - current_count)
    ttl = redis_client.ttl(key)

    return {
        "allowed": current_count <= rate_limit,
        "limit": rate_limit,
        "remaining": remaining,
        "retry_after": max(0, ttl)
    }