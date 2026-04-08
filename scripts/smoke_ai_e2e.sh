#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PY_BIN="${ROOT_DIR}/.venv/bin/python"

echo "[1/6] Backend health"
curl -sS -o /tmp/smoke_backend_health.json -w 'backend_health=%{http_code}\n' http://localhost:8000/health

echo "[2/6] AI service health"
curl -sS -o /tmp/smoke_ai_health.json -w 'ai_health=%{http_code}\n' http://localhost:8001/health
curl -sS -o /tmp/smoke_chat_health.json -w 'chat_health=%{http_code}\n' http://localhost:8001/chat/health

echo "[3/6] Login backend"
TOKEN=$(curl -sS -X POST http://localhost:8000/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"test1@nutriai.com","password":"Test123!"}' | "$PY_BIN" -c 'import sys,json; print(json.load(sys.stdin).get("access_token",""))')

if [[ -z "${TOKEN}" ]]; then
  echo "ERROR: cannot get access token"
  exit 1
fi

echo "[4/6] Chat ask"
curl -sS -o /tmp/smoke_chat_ask.json -w 'chat_ask=%{http_code}\n' \
  -X POST http://localhost:8001/chat/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Chuối có bao nhiêu calo?","top_k":3,"score_threshold":0.35}'

echo "[5/6] Function-calling log food"
curl -sS -o /tmp/smoke_fc.json -w 'function_calling=%{http_code}\n' \
  -X POST http://localhost:8001/chat/function-calling \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer ${TOKEN}" \
  -d '{"query":"I ate one bowl of pho for lunch"}'

echo "[6/6] Summary"
"$PY_BIN" - <<'PY'
import json

def load(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

chat = load('/tmp/smoke_chat_ask.json')
fc = load('/tmp/smoke_fc.json')
chat_health = load('/tmp/smoke_chat_health.json')

print('chat_answer_head:', (chat.get('answer') or '')[:100])
print('chat_sources:', len(chat.get('sources', [])))
print('chat_health_status:', chat_health.get('status'))
print('fc_function_called:', fc.get('function_called'))
print('fc_success:', (fc.get('function_result') or {}).get('success'))
print('fc_message:', (fc.get('answer') or '')[:140])
PY

echo "Smoke test completed."