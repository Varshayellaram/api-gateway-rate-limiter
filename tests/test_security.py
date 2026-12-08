from app.security import generate_api_key, hash_api_key


def test_api_key_generation():
    key = generate_api_key()

    assert key.startswith("sk_live_")
    assert len(key) > 30


def test_api_key_hashing():
    key = generate_api_key()

    hashed_key = hash_api_key(key)

    assert hashed_key != key
    assert hashed_key == hash_api_key(key)