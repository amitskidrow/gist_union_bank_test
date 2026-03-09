#!/usr/bin/env bash
# ─── BFF Demo — Start all services ───────────────────────────────────────────
# Run from: /home/ss/work/333/gist_union_bank_test
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
VENV="$ROOT/.venv/bin"

echo "⬡  BFF Demo — Starting services"
echo "   REST Backend  → :8000"
echo "   GraphQL       → :8001"
echo "   BFF Layer     → :8002"
echo "   React UI      → :5173"
echo ""

# Kill any stale processes
pkill -f "uvicorn main:app" 2>/dev/null || true
sleep 1

# Start Python services
(cd "$ROOT/backend"        && "$VENV/uvicorn" main:app --port 8000 --reload) &
(cd "$ROOT/graphql_service" && "$VENV/uvicorn" main:app --port 8001 --reload) &
(cd "$ROOT/bff"            && "$VENV/uvicorn" main:app --port 8002 --reload) &

sleep 3

# Start React
(cd "$ROOT/frontend" && npm run dev) &

echo ""
echo "✅  All services started"
echo "   React UI:       http://localhost:5173"
echo "   BFF:            http://localhost:8002/docs"
echo "   REST (direct):  http://localhost:8000/docs"
echo "   GraphQL (direct): http://localhost:8001/graphql"
echo ""
echo "Press Ctrl+C to stop all services."
wait
