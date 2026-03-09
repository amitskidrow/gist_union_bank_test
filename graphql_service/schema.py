from __future__ import annotations
import strawberry
from typing import Optional, List
from datetime import datetime
import uuid
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from store import _store


# ─── Types ───────────────────────────────────────────────────────────────────

@strawberry.type
class TodoType:
    id: str
    title: str
    description: Optional[str]
    completed: bool
    priority: str
    created_at: str
    updated_at: Optional[str]


@strawberry.type
class TodoStats:
    total: int
    completed: int
    pending: int
    high_priority: int
    completion_rate: float


# ─── Inputs ──────────────────────────────────────────────────────────────────

@strawberry.input
class CreateTodoInput:
    title: str
    description: Optional[str] = None
    priority: str = "medium"


@strawberry.input
class UpdateTodoInput:
    id: str
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    priority: Optional[str] = None


# ─── Queries ─────────────────────────────────────────────────────────────────

@strawberry.type
class Query:
    @strawberry.field
    def todos(self, completed: Optional[bool] = None, priority: Optional[str] = None) -> List[TodoType]:
        items = list(_store.values())
        if completed is not None:
            items = [t for t in items if t["completed"] == completed]
        if priority:
            items = [t for t in items if t["priority"] == priority]
        items.sort(key=lambda t: t["created_at"], reverse=True)
        return [TodoType(**t) for t in items]

    @strawberry.field
    def todo(self, id: str) -> Optional[TodoType]:
        t = _store.get(id)
        return TodoType(**t) if t else None

    @strawberry.field
    def stats(self) -> TodoStats:
        items = list(_store.values())
        total = len(items)
        completed = sum(1 for t in items if t["completed"])
        pending = total - completed
        high = sum(1 for t in items if t["priority"] == "high")
        rate = round((completed / total * 100), 1) if total else 0.0
        return TodoStats(
            total=total,
            completed=completed,
            pending=pending,
            high_priority=high,
            completion_rate=rate,
        )


# ─── Mutations ───────────────────────────────────────────────────────────────

@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_todo(self, input: CreateTodoInput) -> TodoType:
        tid = str(uuid.uuid4())
        todo = {
            "id": tid,
            "title": input.title,
            "description": input.description,
            "completed": False,
            "priority": input.priority,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": None,
        }
        _store[tid] = todo
        return TodoType(**todo)

    @strawberry.mutation
    def update_todo(self, input: UpdateTodoInput) -> Optional[TodoType]:
        todo = _store.get(input.id)
        if not todo:
            return None
        if input.title is not None:
            todo["title"] = input.title
        if input.description is not None:
            todo["description"] = input.description
        if input.completed is not None:
            todo["completed"] = input.completed
        if input.priority is not None:
            todo["priority"] = input.priority
        todo["updated_at"] = datetime.utcnow().isoformat()
        _store[input.id] = todo
        return TodoType(**todo)

    @strawberry.mutation
    def delete_todo(self, id: str) -> bool:
        if id in _store:
            del _store[id]
            return True
        return False


schema = strawberry.Schema(query=Query, mutation=Mutation)
