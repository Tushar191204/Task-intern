from pymongo import ASCENDING, MongoClient
from pymongo.database import Database

from app.config.settings import settings

mongo_client: MongoClient | None = None
mongo_db: Database | None = None


def connect_mongodb() -> None:
    global mongo_client, mongo_db
    mongo_client = MongoClient(settings.mongo_uri, serverSelectionTimeoutMS=5000)
    mongo_client.admin.command("ping")
    mongo_db = mongo_client[settings.mongo_db_name]
    mongo_db.users.create_index([("email", ASCENDING)], unique=True)
    mongo_db.tasks.create_index([("user_id", ASCENDING), ("uuid", ASCENDING)])


def close_mongodb() -> None:
    if mongo_client:
        mongo_client.close()


def get_mongo_db() -> Database:
    if mongo_db is None:
        raise RuntimeError("MongoDB is not initialized")
    return mongo_db
