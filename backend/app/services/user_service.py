from datetime import datetime, timezone

from app.database.mongodb import get_mongo_db


class UserService:
    def get_profile(self, user: dict) -> dict:
        return user

    def update_profile(self, user: dict, updates: dict) -> dict:
        values = {key: value for key, value in updates.items() if value is not None}
        values["updated_at"] = datetime.now(timezone.utc)
        db = get_mongo_db()
        updated = db.users.find_one_and_update(
            {"_id": user["_id"]}, {"$set": values}, return_document=True
        )
        return updated
