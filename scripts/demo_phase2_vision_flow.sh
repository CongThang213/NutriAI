#!/usr/bin/env bash
#
# Demo script for the Phase-2 Vision flow:
# analyze image -> choose portion -> calculate nutrition -> log meal -> get daily summary
#
# Usage:
#   bash scripts/demo_phase2_vision_flow.sh
#   IMAGE_PATH=ai_services/tests/test_images/test3.jpg USER_HINT="pho bo" bash scripts/demo_phase2_vision_flow.sh
#
# Requirements: docker compose up -d, curl, python3

set -euo pipefail

BACKEND_URL="${BACKEND_URL:-http://localhost:8000}"
AI_URL="${AI_URL:-http://localhost:8001}"
IMAGE_PATH="${IMAGE_PATH:-ai_services/tests/test_images/test2.jpg}"
USER_HINT="${USER_HINT:-com tam}"
MEAL_TYPE="${MEAL_TYPE:-lunch}"
MEAL_DATE="${MEAL_DATE:-$(date +%F)}"
MEAL_TIME="${MEAL_TIME:-12:30:00}"

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "ERROR: missing required command: $1"
    exit 1
  fi
}

require_cmd curl
require_cmd python3

if [ ! -f "$IMAGE_PATH" ]; then
  echo "ERROR: image file not found: $IMAGE_PATH"
  exit 1
fi

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

EMAIL="vision_phase2_${RANDOM}@example.com"
PASSWORD="SecurePass123"
FULL_NAME="Vision Phase2 Demo"

echo "============================================================"
echo "NutriAI Demo - Phase 2 Vision Flow"
echo "Backend: ${BACKEND_URL}"
echo "AI:      ${AI_URL}"
echo "Image:   ${IMAGE_PATH}"
echo "Hint:    ${USER_HINT}"
echo "============================================================"
echo ""

http_json() {
  local method="$1"
  local url="$2"
  local body_file="$3"
  shift 3 || true

  curl -s -w "\n%{http_code}" -X "$method" "$url" \
    -H "Content-Type: application/json" \
    "$@" \
    --data @"$body_file"
}

split_resp() {
  local resp
  resp="$(cat)"
  local code
  code="$(printf "%s" "$resp" | tail -n1)"
  printf "%s" "$resp" | sed '$d' >"$TMP_DIR/last_body.json"
  printf "%s" "$code" >"$TMP_DIR/last_code.txt"
}

print_step() {
  echo ""
  echo "---- $1"
}

print_step "1) Health checks"
curl -s "${BACKEND_URL}/health" | python3 -m json.tool | sed -n '1,20p'
curl -s "${AI_URL}/health" | python3 -m json.tool | sed -n '1,30p'

print_step "2) Register + Login"
cat >"$TMP_DIR/register.json" <<JSON
{"email":"${EMAIL}","password":"${PASSWORD}","full_name":"${FULL_NAME}"}
JSON
http_json POST "${BACKEND_URL}/api/v1/auth/register" "$TMP_DIR/register.json" | split_resp
echo "POST /api/v1/auth/register -> $(cat "$TMP_DIR/last_code.txt")"

cat >"$TMP_DIR/login.json" <<JSON
{"email":"${EMAIL}","password":"${PASSWORD}"}
JSON
http_json POST "${BACKEND_URL}/api/v1/auth/login" "$TMP_DIR/login.json" | split_resp
echo "POST /api/v1/auth/login -> $(cat "$TMP_DIR/last_code.txt")"
ACCESS_TOKEN="$(python3 - <<'PY' "$TMP_DIR/last_body.json"
import json, sys
print(json.load(open(sys.argv[1]))["access_token"])
PY
)"
AUTH_HEADER="Authorization: Bearer ${ACCESS_TOKEN}"
echo "JWT ready (length=${#ACCESS_TOKEN})"

print_step "3) Analyze image"
curl -s -w "\n%{http_code}" -X POST "${AI_URL}/vision/analyze" \
  -F "image=@${IMAGE_PATH}" \
  -F "user_hint=${USER_HINT}" | split_resp
echo "POST /vision/analyze -> $(cat "$TMP_DIR/last_code.txt")"
cp "$TMP_DIR/last_body.json" "$TMP_DIR/vision.json"
python3 - <<'PY' "$TMP_DIR/vision.json"
import json, sys
data = json.load(open(sys.argv[1]))
summary = {
    "food_name": data.get("food_name"),
    "confidence": data.get("confidence"),
    "needs_retry": data.get("needs_retry"),
    "database_match": (data.get("database_match") or {}).get("name_vi"),
    "portion_presets": len(data.get("portion_presets") or []),
}
print(json.dumps(summary, ensure_ascii=False, indent=2))
if data.get("needs_retry"):
    raise SystemExit("Vision result requested retry; choose another image or add a better hint.")
if not (data.get("database_match") or {}).get("item_id"):
    raise SystemExit("Vision result has no usable database_match.")
PY

print_step "4) Calculate nutrition from vision_context"
python3 - <<'PY' "$TMP_DIR/vision.json" "$TMP_DIR/calc_request.json"
import json, sys
vision = json.load(open(sys.argv[1]))
presets = vision.get("portion_presets") or []
selected = next((p for p in presets if p.get("is_default")), presets[0] if presets else None)
payload = {
    "vision_context": vision,
    "quantity": 1,
}
if selected and selected.get("preset_id"):
    payload["preset_id"] = selected["preset_id"]
json.dump(payload, open(sys.argv[2], "w"), ensure_ascii=False)
PY
http_json POST "${AI_URL}/vision/calculate-nutrition" "$TMP_DIR/calc_request.json" | split_resp
echo "POST /vision/calculate-nutrition -> $(cat "$TMP_DIR/last_code.txt")"
cp "$TMP_DIR/last_body.json" "$TMP_DIR/calc_response.json"
python3 - <<'PY' "$TMP_DIR/calc_response.json"
import json, sys
data = json.load(open(sys.argv[1]))
summary = {
    "item_name": data.get("item_name"),
    "selected_portion_label": data.get("selected_portion_label"),
    "selected_portion_grams": data.get("selected_portion_grams"),
    "total_portion_grams": data.get("total_portion_grams"),
    "calories": (data.get("nutrition") or {}).get("calories"),
    "protein_g": (data.get("nutrition") or {}).get("protein_g"),
    "carbs_g": (data.get("nutrition") or {}).get("carbs_g"),
    "fat_g": (data.get("nutrition") or {}).get("fat_g"),
}
print(json.dumps(summary, ensure_ascii=False, indent=2))
PY

print_step "5) Log meal directly from vision_context"
python3 - <<'PY' "$TMP_DIR/vision.json" "$TMP_DIR/log_request.json" "$MEAL_TYPE" "$MEAL_DATE" "$MEAL_TIME"
import json, sys
vision = json.load(open(sys.argv[1]))
meal_type, meal_date, meal_time = sys.argv[3], sys.argv[4], sys.argv[5]
presets = vision.get("portion_presets") or []
selected = next((p for p in presets if p.get("is_default")), presets[0] if presets else None)
payload = {
    "vision_context": vision,
    "quantity": 1,
    "meal_type": meal_type,
    "meal_date": meal_date,
    "meal_time": meal_time,
    "notes": "demo phase2 vision flow"
}
if selected and selected.get("preset_id"):
    payload["preset_id"] = selected["preset_id"]
json.dump(payload, open(sys.argv[2], "w"), ensure_ascii=False)
PY
http_json POST "${AI_URL}/vision/log-meal" "$TMP_DIR/log_request.json" -H "$AUTH_HEADER" | split_resp
echo "POST /vision/log-meal -> $(cat "$TMP_DIR/last_code.txt")"
cp "$TMP_DIR/last_body.json" "$TMP_DIR/log_response.json"
python3 - <<'PY' "$TMP_DIR/log_response.json"
import json, sys
data = json.load(open(sys.argv[1]))
summary = {
    "logged_food_name": (data.get("logged_entry") or {}).get("food_name"),
    "logged_calories": (data.get("logged_entry") or {}).get("calories"),
    "daily_summary_calories": (data.get("daily_summary") or {}).get("total_calories"),
    "daily_summary_meal_count": (data.get("daily_summary") or {}).get("meal_count"),
}
print(json.dumps(summary, ensure_ascii=False, indent=2))
PY

echo ""
echo "============================================================"
echo "DONE. This is the exact Phase-2 flow:"
echo "1) /vision/analyze"
echo "2) /vision/calculate-nutrition"
echo "3) /vision/log-meal"
echo "============================================================"
