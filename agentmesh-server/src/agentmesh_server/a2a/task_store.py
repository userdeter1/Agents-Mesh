from pydantic import BaseModel
from typing import Literal
from datetime import datetime, timezone
import uuid

class Task(BaseModel):
    id: str
    from_agent_id: str
    to_agent_id: str
    status: Literal["submitted", "working", "completed", "failed"]
    input: str
    output: str | None = None
    error: str | None = None
    created_at: datetime
    updated_at: datetime

class TaskStore:
    def __init__(self):
        self._tasks: dict[str, Task] = {}

    def create(self, from_agent_id: str, to_agent_id: str, input: str) -> Task:
        now = datetime.now(timezone.utc)
        task = Task(
            id=str(uuid.uuid4()),
            from_agent_id=from_agent_id,
            to_agent_id=to_agent_id,
            status="submitted",
            input=input,
            created_at=now,
            updated_at=now,
        )
        self._tasks[task.id] = task
        return task

    def get(self, task_id: str) -> Task | None:
        return self._tasks.get(task_id)

    def update_status(self, task_id: str, status: Literal["submitted", "working", "completed", "failed"], output: str | None = None, error: str | None = None) -> None:
        task = self._tasks.get(task_id)
        if task is None:
            return
        task.status = status
        task.output = output
        task.error = error
        task.updated_at = datetime.now(timezone.utc)
