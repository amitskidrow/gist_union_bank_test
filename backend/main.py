import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.todos import router as todos_router

app = FastAPI(
    title="Todo REST API",
    description="Core REST backend — part of the BFF demo. Do NOT call this directly from the frontend.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(todos_router)


@app.get("/health")
async def health():
    return {"service": "rest-backend", "status": "ok", "port": 8000}
