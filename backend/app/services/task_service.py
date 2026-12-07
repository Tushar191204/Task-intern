from datetime import datetime, timezone
from uuid import UUID, uuid4

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.mongodb import get_mongo_db
from app.services.mongodb_task_service import MongoTaskService
from app.services.postgresql_task_service import PostgreSQLTaskService


mongo_tasks = MongoTaskService()


def task_to_response(task: dict, source: str) -> dict:
    task_id = task.get("uuid") or task.get("id")
    due = task.get("due_date")
    created = task.get("created_at")
    updated = task.get("updated_at")
    return {
        "id": UUID(str(task_id)),
        "title": task["title"],
        "description": task.get("description", ""),
        "priority": task["priority"],
        "status": task["status"],
        "due_date": due,
        "storage_type": task["storage_type"],
        "created_at": created or datetime.utcnow(),
        "updated_at": updated or datetime.utcnow(),
        "source": source,
    }


class TaskService:
    def __init__(self, postgres: AsyncSession):
        self.postgres = PostgreSQLTaskService(postgres)

    async def create(self, user_id: str, payload: dict) -> dict:
        storage = payload["storage_type"]
        if storage == "MongoDB":
            document = mongo_tasks.create(user_id, payload)
            return task_to_response(document, "MongoDB")

        if storage == "PostgreSQL":
            task_id = uuid4()
            pg_payload = dict(payload)
            task = await self.postgres.create(user_id, pg_payload, task_id)
            return task_to_response({
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "priority": task.priority,
                "status": task.status,
                "due_date": task.due_date,
                "storage_type": task.storage_type,
                "created_at": task.created_at,
                "updated_at": task.updated_at,
            }, "PostgreSQL")

        task_id = uuid4()
        mongo_payload = dict(payload)
        document = mongo_tasks.create(user_id, mongo_payload, task_id)
        try:
            task = await self.postgres.create(user_id, payload, task_id)
            return task_to_response(document, "Both")
        except Exception as exc:
            get_mongo_db().task_outbox.insert_one({
                "uuid": str(task_id), "user_id": user_id, "operation": "create",
                "payload": mongo_payload, "created_at": datetime.utcnow(), "attempts": 0,
            })
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                detail="Dual database write failed. Task is pending reconciliation.") from exc

    async def reconcile_user(self, user_id: str) -> None:
        db = get_mongo_db()
        for item in db.task_outbox.find({"user_id": user_id}):
            task_id = UUID(item["uuid"])
            operation = item["operation"]
            payload = item.get("payload", {})
            existing = await self.postgres.get_owned(user_id, task_id)

            if operation == "create":
                if not existing:
                    await self.postgres.create(user_id, payload, task_id)
            elif operation == "update":
                if existing:
                    await self.postgres.update(user_id, task_id, payload)
                else:
                    document = mongo_tasks.get_owned(user_id, str(task_id))
                    if document:
                        create_payload = {key: document[key] for key in (
                            "title", "description", "priority", "status", "due_date", "storage_type"
                        )}
                        await self.postgres.create(user_id, create_payload, task_id)
            elif operation == "delete" and existing:
                await self.postgres.delete(user_id, task_id)

            db.task_outbox.delete_one({"_id": item["_id"]})

    async def list(self, user_id: str, storage_type: str | None = None,
                   priority: str | None = None, task_status: str | None = None,
                   search: str | None = None, sort_by: str = "created_at",
                   sort_order: str = "desc", reconcile: bool = True) -> list[dict]:
        if reconcile:
            await self.reconcile_user(user_id)
        mongo = mongo_tasks.list_owned(user_id, storage_type)
        pg = await self.postgres.list_owned(user_id, storage_type)

        combined: dict[str, dict] = {}
        for item in mongo:
            combined[item["uuid"]] = task_to_response(item, "MongoDB")
        for item in pg:
            combined[str(item.id)] = task_to_response({
                "id": item.id, "title": item.title, "description": item.description,
                "priority": item.priority, "status": item.status, "due_date": item.due_date,
                "storage_type": item.storage_type, "created_at": item.created_at,
                "updated_at": item.updated_at,
            }, "PostgreSQL")

        results = list(combined.values())
        if priority:
            results = [item for item in results if item["priority"] == priority]
        if task_status:
            results = [item for item in results if item["status"] == task_status]
        if search:
            needle = search.lower()
            results = [item for item in results if needle in item["title"].lower() or needle in item["description"].lower()]
        priority_rank = {"Low": 0, "Medium": 1, "High": 2}
        def sort_value(item: dict):
            if sort_by == "priority":
                return priority_rank[item["priority"]]
            if sort_by == "title":
                return item["title"].lower()
            value = item.get(sort_by)
            return value.isoformat() if value else "9999-12-31T23:59:59+00:00"

        results.sort(key=sort_value, reverse=sort_order == "desc")
        return results

    async def stats(self, user_id: str) -> dict:
        tasks = await self.list(user_id, reconcile=False)
        now = datetime.now(timezone.utc)
        overdue = 0
        for task in tasks:
            due_date = task["due_date"]
            if task["status"] != "Completed" and due_date:
                if due_date.tzinfo is None:
                    due_date = due_date.replace(tzinfo=timezone.utc)
                if due_date < now:
                    overdue += 1
        return {
            "total": len(tasks),
            "completed": sum(task["status"] == "Completed" for task in tasks),
            "pending": sum(task["status"] == "Pending" for task in tasks),
            "in_progress": sum(task["status"] == "In Progress" for task in tasks),
            "overdue": overdue,
        }

    async def get(self, user_id: str, task_id: UUID) -> dict:
        mongo = mongo_tasks.get_owned(user_id, str(task_id))
        if mongo:
            return task_to_response(mongo, "MongoDB")
        pg = await self.postgres.get_owned(user_id, task_id)
        if pg:
            return task_to_response({
                "id": pg.id, "title": pg.title, "description": pg.description,
                "priority": pg.priority, "status": pg.status, "due_date": pg.due_date,
                "storage_type": pg.storage_type, "created_at": pg.created_at,
                "updated_at": pg.updated_at,
            }, "PostgreSQL")
        raise HTTPException(status_code=404, detail="Task not found")

    async def update(self, user_id: str, task_id: UUID, updates: dict) -> dict:
        mongo = mongo_tasks.get_owned(user_id, str(task_id))
        pg = await self.postgres.get_owned(user_id, task_id)
        storage = mongo["storage_type"] if mongo else (pg.storage_type if pg else None)
        if not storage:
            raise HTTPException(status_code=404, detail="Task not found")

        if storage == "MongoDB":
            updated = mongo_tasks.update(user_id, str(task_id), updates)
            if not updated:
                raise HTTPException(status_code=404, detail="Task not found")
            return task_to_response(updated, "MongoDB")
        if storage == "PostgreSQL":
            updated = await self.postgres.update(user_id, task_id, updates)
            if not updated:
                raise HTTPException(status_code=404, detail="Task not found")
            return task_to_response({"id": updated.id, "title": updated.title,
                                     "description": updated.description, "priority": updated.priority,
                                     "status": updated.status, "due_date": updated.due_date,
                                     "storage_type": updated.storage_type, "created_at": updated.created_at,
                                     "updated_at": updated.updated_at}, "PostgreSQL")

        mongo_updated = mongo_tasks.update(user_id, str(task_id), updates)
        try:
            pg_updated = await self.postgres.update(user_id, task_id, updates)
            if not mongo_updated or not pg_updated:
                raise HTTPException(status_code=404, detail="Task not found")
            return task_to_response(mongo_updated, "Both")
        except Exception as exc:
            get_mongo_db().task_outbox.insert_one({"uuid": str(task_id), "user_id": user_id,
                                                   "operation": "update", "payload": updates,
                                                   "created_at": datetime.utcnow(), "attempts": 0})
            raise HTTPException(status_code=409, detail="Dual update partially failed. Pending reconciliation.") from exc

    async def delete(self, user_id: str, task_id: UUID) -> None:
        mongo = mongo_tasks.get_owned(user_id, str(task_id))
        pg = await self.postgres.get_owned(user_id, task_id)
        storage = mongo["storage_type"] if mongo else (pg.storage_type if pg else None)
        if not storage:
            raise HTTPException(status_code=404, detail="Task not found")

        if storage == "MongoDB":
            mongo_tasks.delete(user_id, str(task_id))
            return
        if storage == "PostgreSQL":
            await self.postgres.delete(user_id, task_id)
            return

        mongo_deleted = mongo_tasks.delete(user_id, str(task_id))
        try:
            pg_deleted = await self.postgres.delete(user_id, task_id)
        except Exception as exc:
            get_mongo_db().task_outbox.insert_one({"uuid": str(task_id), "user_id": user_id,
                                                   "operation": "delete", "payload": {},
                                                   "created_at": datetime.utcnow(), "attempts": 0})
            raise HTTPException(status_code=409, detail="Dual delete partially failed. Pending reconciliation.") from exc
        if not mongo_deleted or not pg_deleted:
            get_mongo_db().task_outbox.insert_one({"uuid": str(task_id), "user_id": user_id,
                                                   "operation": "delete", "payload": {},
                                                   "created_at": datetime.utcnow(), "attempts": 0})
            raise HTTPException(status_code=409, detail="Dual delete partially failed. Pending reconciliation.")
