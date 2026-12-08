import os      #reads env variables
from pymongo import MongoClient   #connects fastapi to mongodb
from dotenv import load_dotenv     #loads env variables

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL")
DATABASE_NAME = os.getenv("DATABASE_NAME")

client = MongoClient(
    MONGODB_URL,
    serverSelectionTimeoutMS=3000
)

db = client[DATABASE_NAME]

def check_database_connection():
    try:
        client.admin.command("ping")
        print("MongoDB connected successfully!")
    except Exception as e:
        print(f"MongoDB connection failed: {e}")