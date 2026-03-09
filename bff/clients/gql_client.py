import httpx
from typing import Any, Dict

GQL_BASE = "http://localhost:8001/graphql"


async def execute(query: str, variables: Dict = None) -> Dict[str, Any]:
    """Send a raw GraphQL query/mutation to the GraphQL service at :8001."""
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    async with httpx.AsyncClient() as client:
        r = await client.post(GQL_BASE, json=payload, timeout=5.0)
        r.raise_for_status()
        body = r.json()
        if "errors" in body:
            raise RuntimeError(f"GraphQL errors: {body['errors']}")
        return body.get("data", {})


# ─── Pre-built query helpers ──────────────────────────────────────────────────

async def fetch_todos(completed=None, priority=None):
    q = """
    query FetchTodos($completed: Boolean, $priority: String) {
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
    data = await execute(q, vars)
    return data.get("todos", [])


async def fetch_stats():
    q = """
    query FetchStats {
        stats {
            total completed pending highPriority completionRate
        }
    }
    """
    data = await execute(q)
    raw = data.get("stats", {})
    # Strawberry serialises to camelCase — normalise to snake_case for BFF Pydantic models
    return {
        "total": raw.get("total", 0),
        "completed": raw.get("completed", 0),
        "pending": raw.get("pending", 0),
        "high_priority": raw.get("highPriority", 0),
        "completion_rate": raw.get("completionRate", 0.0),
    }


async def create_todo_gql(title: str, description: str = None, priority: str = "medium"):
    q = """
    mutation CreateTodo($input: CreateTodoInput!) {
        createTodo(input: $input) {
            id title description completed priority createdAt
        }
    }
    """
    return await execute(q, {"input": {"title": title, "description": description, "priority": priority}})


async def update_todo_gql(id: str, **kwargs):
    q = """
    mutation UpdateTodo($input: UpdateTodoInput!) {
        updateTodo(input: $input) {
            id title description completed priority updatedAt
        }
    }
    """
    return await execute(q, {"input": {"id": id, **kwargs}})


async def delete_todo_gql(id: str):
    q = """
    mutation DeleteTodo($id: String!) {
        deleteTodo(id: $id)
    }
    """
    return await execute(q, {"id": id})
