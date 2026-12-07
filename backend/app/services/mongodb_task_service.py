from datetime import datetime, timezone
from uuid import UUID, uuid4

from bson import ObjectId

from app.database.mongodb import get_mongo_db


def mongo_task_document(user_id: str, payload: dict, task_id: UUID | None = None) -> dict:
    now = datetime.now(timezone.utc)
    document = {
        "uuid": str(task_id or uuid4()),
        "user_id": user_id,
        "title": payload["title"],
        "description": payload.get("description", ""),
        "priority": payload["priority"],
        "status": payload["status"],
        "due_date": payload.get("due_date"),
        "storage_type": payload["storage_type"],
        "created_at": now,
        "updated_at": now,
    }
    return document


class MongoTaskService:
    def create(self, user_id: str, payload: dict, task_id: UUID | None = None) -> dict:
        db = get_mongo_db()
        document = mongo_task_document(user_id, payload, task_id)
        db.tasks.insert_one(document)
        return document

    def get_owned(self, user_id: str, task_id: str) -> dict | None:
        return get_mongo_db().tasks.find_one({"uuid": task_id, "user_id": user_id})

    def list_owned(self, user_id: str, storage_type: str | None = None) -> list[dict]:
        query: dict = {"user_id": user_id}
        if storage_type:
            query["storage_type"] = storage_type
        return list(get_mongo_db().tasks.find(query).sort("created_at", -1))

    def update(self, user_id: str, task_id: str, updates: dict) -> dict | None:
        updates = {
            key: value for key, value in updates.items()
            if value is not None or key == "due_date"
        }
        updates["updated_at"] = datetime.now(timezone.utc)
        result = get_mongo_db().tasks.find_one_and_update(
            {"uuid": task_id, "user_id": user_id},
            {"$set": updates},
            return_document=True,
        )
        return result

    def delete(self, user_id: str, task_id: str) -> bool:
        result = get_mongo_db().tasks.delete_one({"uuid": task_id, "user_id": user_id})
        return result.deleted_count == 1
