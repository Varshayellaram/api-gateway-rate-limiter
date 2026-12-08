from app.client_service import create_client, get_client_by_api_key
from app.security import generate_api_key

api_key = generate_api_key()

create_client(
    client_id="shopeasy_01",
    client_name="ShopEasy",
    api_key=api_key,
    rate_limit=5
)

client = get_client_by_api_key(api_key)

if client:
    print("Client authenticated:", client["client_name"])
else:
    print("Invalid API key")

food_api_key = generate_api_key()

create_client(
    client_id="foodexpress_01",
    client_name="FoodExpress",
    api_key=food_api_key,
    rate_limit=3
)

print("FoodExpress API Key:", food_api_key)