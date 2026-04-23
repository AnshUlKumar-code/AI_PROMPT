from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os
load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "aiprompto")
client = AsyncIOMotorClient(MONGO_URI)
database = client[DB_NAME]
categories_collection = database["categories"]
works_collection = database["works"]
conditions_collection = database["conditions"]
adkeys_collection = database["adkeys"]
fcm_tokens_collection = database["fcm_tokens"]
