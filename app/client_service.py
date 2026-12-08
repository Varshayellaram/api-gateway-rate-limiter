from app.database import db
from app.security import hash_api_key

api_keys_collection = db["api_keys"]


def create_client(client_id, client_name, api_key, rate_limit):
    document = {
        "client_id": client_id,
        "client_name": client_name,
        "key_hash": hash_api_key(api_key),
        "rate_limit": rate_limit,
        "window_seconds": 60,
        "is_active": True
    }

    api_keys_collection.insert_one(document)

    return document

def get_client_by_api_key(api_key):
    key_hash = hash_api_key(api_key)

    client = api_keys_collection.find_one({
        "key_hash": key_hash
    })

    return client