from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.postgresql import get_postgres_session
from app.dependencies.auth import get_current_user, require_csrf
from app.schemas.tasks import TaskCreate, TaskResponse, TaskUpdate
from app.services.task_service import TaskService

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


def service(session: AsyncSession = Depends(get_postgres_session)):
    return TaskService(session)


@router.post("", response_model=TaskResponse, dependencies=[Depends(require_csrf)], status_code=201)
async def create_task(payload: TaskCreate, user: dict = Depends(get_current_user),
                      task_service: TaskService = Depends(service)):
    return await task_service.create(str(user["_id"]), payload.model_dump())


@router.get("")
async def list_tasks(storage_type: str | None = None, priority: str | None = None,
                     status: str | None = None, search: str | None = None,
                     sort_by: Literal["created_at", "due_date", "priority", "title"] = "created_at",
                     sort_order: Literal["asc", "desc"] = "desc",
                     page: int = Query(default=1, ge=1), page_size: int = Query(default=50, ge=1, le=200),
                     user: dict = Depends(get_current_user), task_service: TaskService = Depends(service)):
    items = await task_service.list(str(user["_id"]), storage_type, priority, status, search,
                                    sort_by, sort_order)
    start = (page - 1) * page_size
    paged = items[start:start + page_size]
    return {"items": paged, "total": len(items), "page": page, "page_size": page_size}


@router.get("/stats")
async def task_stats(user: dict = Depends(get_current_user),
                     task_service: TaskService = Depends(service)):
    return await task_service.stats(str(user["_id"]))


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: UUID, user: dict = Depends(get_current_user),
                   task_service: TaskService = Depends(service)):
    return await task_service.get(str(user["_id"]), task_id)


@router.put("/{task_id}", response_model=TaskResponse, dependencies=[Depends(require_csrf)])
async def update_task(task_id: UUID, payload: TaskUpdate, user: dict = Depends(get_current_user),
                      task_service: TaskService = Depends(service)):
    return await task_service.update(str(user["_id"]), task_id, payload.model_dump(exclude_unset=True))


@router.delete("/{task_id}", dependencies=[Depends(require_csrf)], status_code=204)
async def delete_task(task_id: UUID, user: dict = Depends(get_current_user),
                      task_service: TaskService = Depends(service)):
    await task_service.delete(str(user["_id"]), task_id)
