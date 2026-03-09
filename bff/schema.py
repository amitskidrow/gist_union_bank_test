from __future__ import annotations
import strawberry
from typing import Optional, List
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clients import gql_client, rest_client


# ─── BFF-owned GraphQL types (web-optimised field set) ────────────────────────

@strawberry.type
class WebTodo:
    """Web-tailored Todo — BFF adds displayStatus and priorityLabel."""
    id: str
    title: str
    description: Optional[str]
    completed: bool
    priority: str
    display_status: str
    priority_label: str
    created_at: str


@strawberry.type
class WebStats:
    total: int
    completed: int
    pending: int
    high_priority: int
    completion_rate: float


@strawberry.input
class WebCreateTodoInput:
    title: str
    description: Optional[str] = None
    priority: str = "medium"


@strawberry.input
class WebUpdateTodoInput:
    id: str
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    priority: Optional[str] = None


def _enrich(raw: dict) -> WebTodo:
    labels = {"high": "🔴 High", "medium": "🟡 Medium", "low": "🟢 Low"}
    # Handle both camelCase (from GQL service JSON) and snake_case (REST)
    created = raw.get("createdAt") or raw.get("created_at", "")
    return WebTodo(
        id=raw["id"],
        title=raw["title"],
        description=raw.get("description"),
        completed=raw["completed"],
        priority=raw["priority"],
        display_status="Done" if raw["completed"] else ("In Progress" if raw["priority"] == "high" else "Pending"),
        priority_label=labels.get(raw["priority"], raw["priority"]),
        created_at=created,
    )


# ─── BFF Query ────────────────────────────────────────────────────────────────

@strawberry.type
class Query:
    @strawberry.field
    async def web_todos(
        self,
        completed: Optional[bool] = None,
        priority: Optional[str] = None,
    ) -> List[WebTodo]:
        """
        BFF GraphQL query — proxies to GraphQL service at :8001.
        Returns web-optimised payload with enriched display fields.
        """
        q = """
        query GetTodos($completed: Boolean, $priority: String) {
            todos(completed: $completed, priority: $priority) {
                id title description completed priority createdAt updatedAt
            }
        }
        """
        vars = {}
        if completed is not None:
            vars["completed"] = completed
        if priority:
            vars["priority"] = priority
        data = await gql_client.execute(q, vars)
        return [_enrich(t) for t in data.get("todos", [])]

    @strawberry.field
    async def web_stats(self) -> WebStats:
        """BFF stats query — proxied from GraphQL service :8001."""
        data = await gql_client.fetch_stats()
        return WebStats(
            total=data.get("total", 0),
            completed=data.get("completed", 0),
            pending=data.get("pending", 0),
            high_priority=data.get("highPriority", 0),
            completion_rate=data.get("completionRate", 0.0),
        )


# ─── BFF Mutation ─────────────────────────────────────────────────────────────

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def web_create_todo(self, input: WebCreateTodoInput) -> WebTodo:
        """BFF create mutation — calls REST backend :8000."""
        raw = await rest_client.create_todo({
            "title": input.title,
            "description": input.description,
            "priority": input.priority,
        })
        return _enrich(raw)

    @strawberry.mutation
    async def web_update_todo(self, input: WebUpdateTodoInput) -> Optional[WebTodo]:
        """BFF update mutation — calls REST backend :8000."""
        updates = {}
        if input.title is not None:
            updates["title"] = input.title
        if input.description is not None:
            updates["description"] = input.description
        if input.completed is not None:
            updates["completed"] = input.completed
        if input.priority is not None:
            updates["priority"] = input.priority
        raw = await rest_client.update_todo(input.id, updates)
        return _enrich(raw)

    @strawberry.mutation
    async def web_delete_todo(self, id: str) -> bool:
        """BFF delete mutation — calls REST backend :8000."""
        await rest_client.delete_todo(id)
        return True


bff_schema = strawberry.Schema(query=Query, mutation=Mutation)
