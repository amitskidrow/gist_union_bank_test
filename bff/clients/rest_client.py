import httpx
from typing import Optional, List, Dict, Any

REST_BASE = "http://localhost:8000/api/v1"


async def list_todos(completed: Optional[bool] = None, priority: Optional[str] = None) -> List[Dict]:
    params = {}
    if completed is not None:
        params["completed"] = str(completed).lower()
    if priority:
        params["priority"] = priority
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{REST_BASE}/todos", params=params, timeout=5.0)
        r.raise_for_status()
        return r.json()


async def get_todo(todo_id: str) -> Dict:
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{REST_BASE}/todos/{todo_id}", timeout=5.0)
        r.raise_for_status()
        return r.json()


async def create_todo(payload: Dict) -> Dict:
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{REST_BASE}/todos", json=payload, timeout=5.0)
        r.raise_for_status()
        return r.json()


async def update_todo(todo_id: str, payload: Dict) -> Dict:
    async with httpx.AsyncClient() as client:
        r = await client.put(f"{REST_BASE}/todos/{todo_id}", json=payload, timeout=5.0)
        r.raise_for_status()
        return r.json()


async def delete_todo(todo_id: str) -> None:
    async with httpx.AsyncClient() as client:
        r = await client.delete(f"{REST_BASE}/todos/{todo_id}", timeout=5.0)
        r.raise_for_status()
