from pymongo import MongoClient
from pymongo.server_api import ServerApi
import os

from dotenv import load_dotenv
load_dotenv()

uri = os.getenv("MONGO_URI")

client = None
db = None
economy = None


def init_mongo():
    global client, db, economy

    if not uri:
        print("❌ MONGO_URI is missing from environment")
        return

    client = MongoClient(uri, server_api=ServerApi('1'))

    try:
        client.admin.command('ping')
        print("✅ MongoDB connected successfully")

        db = client["discord_bot"]
        economy = db["economy"]

    except Exception as e:
        print("❌ MongoDB connection failed")
        print(e)


def get_db():
    return db

def get_economy():
    return economy