import pytest
from pydantic import ValidationError

from app.schemas.tasks import TaskCreate, TaskUpdate


def test_task_requires_one_supported_storage_type():
    payload = {
        "title": "Review release plan",
        "description": "",
        "priority": "Medium",
        "status": "Pending",
    }
    with pytest.raises(ValidationError):
        TaskCreate(**payload)

    task = TaskCreate(**payload, storage_type="Both")
    assert task.storage_type == "Both"


def test_task_rejects_unsupported_storage_type():
    with pytest.raises(ValidationError):
        TaskCreate(title="Task", storage_type="Redis")


def test_due_date_can_be_cleared_during_update():
    update = TaskUpdate.model_validate({"due_date": None})
    assert "due_date" in update.model_fields_set
    assert update.due_date is None
