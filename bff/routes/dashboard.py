import asyncio
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from clients import rest_client, gql_client

router = APIRouter(prefix="/bff", tags=["bff-dashboard"])


class DashboardTodo(BaseModel):
    id: str
    title: str
    completed: bool
    priority: str
    priority_label: str
    display_status: str


class DashboardResponse(BaseModel):
    """
    THE centrepiece BFF endpoint.
    A single call to /bff/dashboard returns:
      - todos list (from REST backend :8000)
      - aggregated stats (from GraphQL service :8001)
    The frontend never makes separate calls to each service.
    """
    todos: List[DashboardTodo]
    stats: dict
    data_sources: dict  # transparency field — shows BFF aggregation in action


def _enrich(raw: dict) -> DashboardTodo:
    labels = {"high": "🔴 High", "medium": "🟡 Medium", "low": "🟢 Low"}
    return DashboardTodo(
        id=raw["id"],
        title=raw["title"],
        completed=raw["completed"],
        priority=raw["priority"],
        priority_label=labels.get(raw["priority"], raw["priority"]),
        display_status="Done" if raw["completed"] else ("In Progress" if raw["priority"] == "high" else "Pending"),
    )


@router.get("/dashboard", response_model=DashboardResponse)
async def dashboard():
    """
    BFF Aggregation endpoint — parallel fan-out to REST + GraphQL.
    This single call replaces what would otherwise be 2+ separate client calls.
    Demonstrates: 'One BFF call replaces 7-8 backend calls' (The ServerSide article).
    """
    try:
        # Parallel fan-out — BFF calls REST and GraphQL simultaneously
        rest_task = rest_client.list_todos()
        gql_task = gql_client.fetch_stats()
        todos_raw, stats = await asyncio.gather(rest_task, gql_task)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"BFF aggregation failed: {str(e)}")

    return DashboardResponse(
        todos=[_enrich(t) for t in todos_raw],
        stats=stats,
        data_sources={
            "todos": "REST API → http://localhost:8000/api/v1/todos",
            "stats": "GraphQL → http://localhost:8001/graphql (query: stats)",
            "aggregated_by": "BFF → http://localhost:8002/bff/dashboard",
        },
    )
