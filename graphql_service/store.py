from datetime import datetime
import uuid

# GraphQL service's own in-memory store (matches same seed as REST backend for demo coherence)
_store: dict = {}


def _seed():
    seeds = [
        {"title": "Design BFF architecture diagram", "priority": "high", "completed": True,
         "description": "Draw the full component flow showing REST + GraphQL aggregation"},
        {"title": "Implement REST backend", "priority": "high", "completed": True,
         "description": "FastAPI CRUD for todos on port 8000"},
        {"title": "Implement GraphQL service", "priority": "high", "completed": False,
         "description": "Strawberry schema with queries and mutations on port 8001"},
        {"title": "Build BFF layer", "priority": "high", "completed": False,
         "description": "Aggregation layer on port 8002 — the centrepiece"},
        {"title": "Build React frontend", "priority": "medium", "completed": False,
         "description": "Vite + Apollo Client, only talks to BFF"},
        {"title": "Write presentation notes", "priority": "low", "completed": False,
         "description": "Explain pattern trade-offs (Netflix / SoundCloud examples)"},
    ]
    for s in seeds:
        tid = str(uuid.uuid4())
        _store[tid] = {
            "id": tid,
            "title": s["title"],
            "description": s.get("description"),
            "completed": s["completed"],
            "priority": s["priority"],
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": None,
        }


_seed()
