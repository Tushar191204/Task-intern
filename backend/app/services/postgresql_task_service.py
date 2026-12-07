from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task_model import PostgreSQLTask


class PostgreSQLTaskService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user_id: str, payload: dict, task_id: UUID) -> PostgreSQLTask:
        statement = insert(PostgreSQLTask).values(id=task_id, user_id=user_id, **payload)
        statement = statement.on_conflict_do_nothing(index_elements=[PostgreSQLTask.id])
        await self.session.execute(statement)
        await self.session.commit()
        task = await self.get_owned(user_id, task_id)
        if task is None:
            raise RuntimeError("Task UUID already belongs to another user")
        return task

    async def get_owned(self, user_id: str, task_id: UUID) -> PostgreSQLTask | None:
        result = await self.session.execute(
            select(PostgreSQLTask).where(PostgreSQLTask.id == task_id, PostgreSQLTask.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def list_owned(self, user_id: str, storage_type: str | None = None) -> list[PostgreSQLTask]:
        statement = select(PostgreSQLTask).where(PostgreSQLTask.user_id == user_id)
        if storage_type:
            statement = statement.where(PostgreSQLTask.storage_type == storage_type)
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def update(self, user_id: str, task_id: UUID, updates: dict) -> PostgreSQLTask | None:
        task = await self.get_owned(user_id, task_id)
        if not task:
            return None
        for key, value in updates.items():
            if value is not None or key == "due_date":
                setattr(task, key, value)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def delete(self, user_id: str, task_id: UUID) -> bool:
        task = await self.get_owned(user_id, task_id)
        if not task:
            return False
        await self.session.delete(task)
        await self.session.commit()
        return True
