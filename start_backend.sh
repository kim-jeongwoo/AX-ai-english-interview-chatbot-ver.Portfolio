#!/bin/bash
# 저장소 위치와 무관하게 동작하도록 스크립트 기준 상대 경로 사용
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/backend"
set -a
source .env
set +a
exec "$SCRIPT_DIR/venv/bin/uvicorn" app:app --host 0.0.0.0 --port "${BACKEND_PORT:-8000}"
