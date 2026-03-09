import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from strawberry.fastapi import GraphQLRouter
from schema import bff_schema
from routes.todos import router as todos_router
from routes.dashboard import router as dashboard_router

app = FastAPI(
    title="BFF — Backend for Frontend",
    description=(
        "The BFF layer. The React frontend ONLY talks to this service.\n\n"
        "**Architecture:**\n"
        "- `/bff/todos/*` → proxied & enriched from REST API (:8000)\n"
        "- `/bff/dashboard` → parallel fan-out to REST (:8000) + GraphQL (:8001)\n"
        "- `/graphql` → BFF-owned GraphQL schema (proxies internals to :8001)\n\n"
        "_Ref: The ServerSide — How the BFF pattern works_"
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# REST surface
app.include_router(todos_router)
app.include_router(dashboard_router)

# GraphQL surface (BFF-owned schema)
graphql_app = GraphQLRouter(bff_schema)
app.include_router(graphql_app, prefix="/graphql")


@app.get("/health")
async def health():
    return {
        "service": "bff",
        "status": "ok",
        "port": 8002,
        "upstreams": {
            "rest_backend": "http://localhost:8000",
            "graphql_service": "http://localhost:8001",
        },
    }
