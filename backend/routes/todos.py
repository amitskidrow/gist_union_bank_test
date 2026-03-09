from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, HTTPException
import uuid
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models import Todo, TodoCreate, TodoUpdate
from store import _store

router = APIRouter(prefix="/api/v1/todos", tags=["todos"])


@router.get("", response_model=List[Todo])
async def list_todos(completed: Optional[bool] = None, priority: Optional[str] = None):
    todos = list(_store.values())
    if completed is not None:
        todos = [t for t in todos if t["completed"] == completed]
    if priority:
        todos = [t for t in todos if t["priority"] == priority]
    todos.sort(key=lambda t: t["created_at"], reverse=True)
    return todos


@router.post("", response_model=Todo, status_code=201)
async def create_todo(payload: TodoCreate):
    tid = str(uuid.uuid4())
    todo = {
        "id": tid,
        **payload.model_dump(),
        "completed": False,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": None,
    }
    _store[tid] = todo
    return todo


@router.get("/{todo_id}", response_model=Todo)
async def get_todo(todo_id: str):
    todo = _store.get(todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@router.put("/{todo_id}", response_model=Todo)
async def update_todo(todo_id: str, payload: TodoUpdate):
    todo = _store.get(todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    updates = payload.model_dump(exclude_none=True)
    todo.update(updates)
    todo["updated_at"] = datetime.utcnow().isoformat()
    _store[todo_id] = todo
    return todo


@router.delete("/{todo_id}", status_code=204)
async def delete_todo(todo_id: str):
    if todo_id not in _store:
        raise HTTPException(status_code=404, detail="Todo not found")
    del _store[todo_id]
