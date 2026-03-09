from typing import Optional, List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from clients import rest_client

router = APIRouter(prefix="/bff/todos", tags=["bff-todos"])

# ─── BFF-shaped response models ──────────────────────────────────────────────

class BffTodo(BaseModel):
    id: str
    title: str
    description: Optional[str]
    completed: bool
    priority: str
    # BFF-enriched fields (not in raw backend)
    display_status: str        # "Done" | "In Progress" | "Pending"
    priority_label: str        # "🔴 High" | "🟡 Medium" | "🟢 Low"
    created_at: str
    updated_at: Optional[str]


class TodoCreatePayload(BaseModel):
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    priority: str = "medium"


class TodoUpdatePayload(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    priority: Optional[str] = None


def _enrich(raw: dict) -> BffTodo:
    """BFF enrichment — add client-tailored display fields."""
    priority_labels = {"high": "🔴 High", "medium": "🟡 Medium", "low": "🟢 Low"}
    return BffTodo(
        **raw,
        display_status="Done" if raw["completed"] else ("In Progress" if raw["priority"] == "high" else "Pending"),
        priority_label=priority_labels.get(raw["priority"], raw["priority"]),
    )


@router.get("", response_model=List[BffTodo])
async def list_todos(completed: Optional[bool] = None, priority: Optional[str] = None):
    """
    BFF REST surface — returns enriched todos shaped for the web client.
    Internally calls the REST backend at :8000.
    """
    try:
        raw = await rest_client.list_todos(completed=completed, priority=priority)
        return [_enrich(t) for t in raw]
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"REST backend error: {str(e)}")


@router.get("/{todo_id}", response_model=BffTodo)
async def get_todo(todo_id: str):
    try:
        raw = await rest_client.get_todo(todo_id)
        return _enrich(raw)
    except Exception as e:
        if "404" in str(e):
            raise HTTPException(status_code=404, detail="Todo not found")
        raise HTTPException(status_code=502, detail=f"REST backend error: {str(e)}")


@router.post("", response_model=BffTodo, status_code=201)
async def create_todo(payload: TodoCreatePayload):
    try:
        raw = await rest_client.create_todo(payload.model_dump())
        return _enrich(raw)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"REST backend error: {str(e)}")


@router.put("/{todo_id}", response_model=BffTodo)
async def update_todo(todo_id: str, payload: TodoUpdatePayload):
    try:
        raw = await rest_client.update_todo(todo_id, payload.model_dump(exclude_none=True))
        return _enrich(raw)
    except Exception as e:
        if "404" in str(e):
            raise HTTPException(status_code=404, detail="Todo not found")
        raise HTTPException(status_code=502, detail=f"REST backend error: {str(e)}")


@router.delete("/{todo_id}", status_code=204)
async def delete_todo(todo_id: str):
    try:
        await rest_client.delete_todo(todo_id)
    except Exception as e:
        if "404" in str(e):
            raise HTTPException(status_code=404, detail="Todo not found")
        raise HTTPException(status_code=502, detail=f"REST backend error: {str(e)}")
