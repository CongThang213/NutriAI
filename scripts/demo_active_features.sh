#!/usr/bin/env bash
#
# Live demo script: test "active" NutriAI features quickly with curl.
# Usage:
#   bash scripts/demo_active_features.sh
#
# Requirements: docker compose up -d, curl, python3
#
# Notes:
# - Creates a fresh demo user each run (random email) to avoid conflicts.
# - Skips AI endpoints that require Gemini if GOOGLE_API_KEY is missing.
# - Does NOT test Vision image upload (needs a real image file).
#

set -euo pipefail

BACKEND_URL="${BACKEND_URL:-http://localhost:8000}"
AI_URL="${AI_URL:-http://localhost:8001}"

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "ERROR: missing required command: $1"
    exit 1
  fi
}

require_cmd curl
require_cmd python3

echo "============================================================"
echo "NutriAI Live Demo - Active Features"
echo "Backend: ${BACKEND_URL}"
echo "AI:      ${AI_URL}"
echo "============================================================"
echo ""

http() {
  # Args: METHOD URL [JSON_BODY] [HEADER...]
  local method="$1"
  local url="$2"
  local body="${3:-}"
  shift 3 || true

  if [ -n "$body" ]; then
    curl -s -w "\n%{http_code}" -X "$method" "$url" \
      -H "Content-Type: application/json" \
      "$@" \
      -d "$body"
  else
    curl -s -w "\n%{http_code}" -X "$method" "$url" \
      "$@" \
      -H "Content-Type: application/json"
  fi
}

split_resp() {
  # stdin: curl body + trailing http code line
  # outputs: body to stdout, code to stderr (prefixed "HTTP_CODE=")
  local resp
  resp="$(cat)"
  local code
  code="$(printf "%s" "$resp" | tail -n1)"
  printf "HTTP_CODE=%s\n" "$code" >&2
  printf "%s" "$resp" | sed '$d'
}

print_step() {
  echo ""
  echo "---- $1"
}

get_code() {
  # stdin: split_resp stderr line "HTTP_CODE=..."
  sed -n 's/^HTTP_CODE=//p'
}

TODAY="$(date +%F)"
EMAIL="demo_${TODAY}_$RANDOM@nutriai.local"
PASSWORD="DemoPass123!"
FULL_NAME="Demo User"

print_step "1) Health checks"
{
  echo "GET ${BACKEND_URL}/health"
  resp="$(http GET "${BACKEND_URL}/health" "" | split_resp 2> >(tee /tmp/nutriai_demo_code_backend_health >&2))"
  code="$(cat /tmp/nutriai_demo_code_backend_health | get_code)"
  echo "Status: ${code}"
  echo "${resp}" | head -n 20
}
{
  echo ""
  echo "GET ${AI_URL}/health"
  resp="$(http GET "${AI_URL}/health" "" | split_resp 2> >(tee /tmp/nutriai_demo_code_ai_health >&2))"
  code="$(cat /tmp/nutriai_demo_code_ai_health | get_code)"
  echo "Status: ${code}"
  echo "${resp}" | head -n 20
}

print_step "2) Register + Login -> JWT"
register_body="$(cat <<JSON
{"email":"${EMAIL}","password":"${PASSWORD}","full_name":"${FULL_NAME}"}
JSON
)"
resp="$(http POST "${BACKEND_URL}/api/v1/auth/register" "$register_body" | split_resp 2> >(tee /tmp/nutriai_demo_code_register >&2))"
code="$(cat /tmp/nutriai_demo_code_register | get_code)"
echo "POST /api/v1/auth/register -> ${code} (email=${EMAIL})"

login_body="$(cat <<JSON
{"email":"${EMAIL}","password":"${PASSWORD}"}
JSON
)"
login_json="$(http POST "${BACKEND_URL}/api/v1/auth/login" "$login_body" | split_resp 2> >(tee /tmp/nutriai_demo_code_login >&2))"
code="$(cat /tmp/nutriai_demo_code_login | get_code)"
echo "POST /api/v1/auth/login -> ${code}"
ACCESS_TOKEN="$(printf "%s" "$login_json" | python3 -c 'import sys, json; print(json.load(sys.stdin)["access_token"])')"
AUTH_HEADER="Authorization: Bearer ${ACCESS_TOKEN}"
echo "JWT: ok (token length: ${#ACCESS_TOKEN})"

print_step "3) Update profile + Create goal"
profile_body='{"height_cm":170,"activity_level":"lightly_active","gender":"male","timezone":"Asia/Ho_Chi_Minh","language":"vi"}'
resp="$(http PATCH "${BACKEND_URL}/api/v1/users/me/profile" "$profile_body" -H "$AUTH_HEADER" | split_resp 2> >(tee /tmp/nutriai_demo_code_profile >&2))"
code="$(cat /tmp/nutriai_demo_code_profile | get_code)"
echo "PATCH /api/v1/users/me/profile -> ${code}"
echo "${resp}" | head -n 25

goal_body="$(cat <<JSON
{"goal_type":"weight_loss","current_weight_kg":70,"target_weight_kg":68,"target_date":"$(date -d "+30 days" +%F 2>/dev/null || date +%F)","weekly_weight_change_kg":0.5}
JSON
)"
resp="$(http POST "${BACKEND_URL}/api/v1/users/me/goals" "$goal_body" -H "$AUTH_HEADER" | split_resp 2> >(tee /tmp/nutriai_demo_code_goal >&2))"
code="$(cat /tmp/nutriai_demo_code_goal | get_code)"
echo "POST /api/v1/users/me/goals -> ${code}"
echo "${resp}" | head -n 25

print_step "4) Foods -> Get servings -> Log meal -> Daily summary"
foods_json="$(http GET "${BACKEND_URL}/api/v1/foods?limit=5&verified_only=true" "" | split_resp 2> >(tee /tmp/nutriai_demo_code_food_search >&2))"
code="$(cat /tmp/nutriai_demo_code_food_search | get_code)"
echo "GET /api/v1/foods?limit=5&verified_only=true -> ${code}"
FOOD_ID="$(printf "%s" "$foods_json" | python3 -c 'import sys, json; d=json.load(sys.stdin); print(d["foods"][0]["food_id"])')"
FOOD_NAME="$(printf "%s" "$foods_json" | python3 -c 'import sys, json; d=json.load(sys.stdin); print(d["foods"][0].get("name_vi",""))')"
echo "Picked food_id=${FOOD_ID} (${FOOD_NAME})"

food_detail="$(http GET "${BACKEND_URL}/api/v1/foods/${FOOD_ID}" "" | split_resp 2> >(tee /tmp/nutriai_demo_code_food_detail >&2))"
code="$(cat /tmp/nutriai_demo_code_food_detail | get_code)"
echo "GET /api/v1/foods/{food_id} -> ${code}"
SERVING_ID="$(printf "%s" "$food_detail" | python3 -c 'import sys, json; d=json.load(sys.stdin); print(d["servings"][0]["serving_id"])')"
SERVING_DESC="$(printf "%s" "$food_detail" | python3 -c 'import sys, json; d=json.load(sys.stdin); print(d["servings"][0].get("description",""))')"
echo "Picked serving_id=${SERVING_ID} (${SERVING_DESC})"

log_body="$(cat <<JSON
{"food_id":"${FOOD_ID}","serving_id":"${SERVING_ID}","meal_type":"lunch","meal_date":"${TODAY}","quantity":1,"meal_time":"12:15:00","notes":"demo log"}
JSON
)"
resp="$(http POST "${BACKEND_URL}/api/v1/food-logs/" "$log_body" -H "$AUTH_HEADER" | split_resp 2> >(tee /tmp/nutriai_demo_code_log_meal >&2))"
code="$(cat /tmp/nutriai_demo_code_log_meal | get_code)"
echo "POST /api/v1/food-logs/ -> ${code}"
echo "${resp}" | head -n 25

resp="$(http GET "${BACKEND_URL}/api/v1/food-logs/summary?meal_date=${TODAY}" "" -H "$AUTH_HEADER" | split_resp 2> >(tee /tmp/nutriai_demo_code_summary >&2))"
code="$(cat /tmp/nutriai_demo_code_summary | get_code)"
echo "GET /api/v1/food-logs/summary -> ${code}"
echo "${resp}" | head -n 40

print_step "5) Analytics + Recommendations"
resp="$(http GET "${BACKEND_URL}/api/v1/analytics/weekly-summary" "" -H "$AUTH_HEADER" | split_resp 2> >(tee /tmp/nutriai_demo_code_weekly >&2))"
code="$(cat /tmp/nutriai_demo_code_weekly | get_code)"
echo "GET /api/v1/analytics/weekly-summary -> ${code}"
echo "${resp}" | head -n 40

resp="$(http GET "${BACKEND_URL}/api/v1/recommendations/next-meal?meal_type=dinner" "" -H "$AUTH_HEADER" | split_resp 2> >(tee /tmp/nutriai_demo_code_reco >&2))"
code="$(cat /tmp/nutriai_demo_code_reco | get_code)"
echo "GET /api/v1/recommendations/next-meal -> ${code}"
echo "${resp}" | head -n 60

print_step "6) Recipes + Meal plan generate"
recipes_json="$(http GET "${BACKEND_URL}/api/v1/recipes?limit=3" "" | split_resp 2> >(tee /tmp/nutriai_demo_code_recipe_search >&2))"
code="$(cat /tmp/nutriai_demo_code_recipe_search | get_code)"
echo "GET /api/v1/recipes?limit=3 -> ${code}"
RECIPE_ID="$(printf "%s" "$recipes_json" | python3 -c 'import sys, json; d=json.load(sys.stdin); print(d[0]["recipe_id"])')"
echo "Picked recipe_id=${RECIPE_ID}"

resp="$(http GET "${BACKEND_URL}/api/v1/recipes/${RECIPE_ID}" "" -H "$AUTH_HEADER" | split_resp 2> >(tee /tmp/nutriai_demo_code_recipe_detail >&2))"
code="$(cat /tmp/nutriai_demo_code_recipe_detail | get_code)"
echo "GET /api/v1/recipes/{recipe_id} -> ${code}"
echo "${resp}" | head -n 40

resp="$(http GET "${BACKEND_URL}/api/v1/recipes/${RECIPE_ID}/portions" "" | split_resp 2> >(tee /tmp/nutriai_demo_code_recipe_portions >&2))"
code="$(cat /tmp/nutriai_demo_code_recipe_portions | get_code)"
echo "GET /api/v1/recipes/{recipe_id}/portions -> ${code}"
echo "${resp}" | head -n 40

resp="$(http POST "${BACKEND_URL}/api/v1/meal-plans/generate?plan_name=Demo&days=3" "" -H "$AUTH_HEADER" | split_resp 2> >(tee /tmp/nutriai_demo_code_mealplan >&2))"
code="$(cat /tmp/nutriai_demo_code_mealplan | get_code)"
echo "POST /api/v1/meal-plans/generate -> ${code}"
echo "${resp}" | head -n 40

print_step "7) AI: Nutrition search + Weekly insights (optional)"
resp="$(http POST "${AI_URL}/nutrition/search" '{"query":"pho bo","return_top_k":true,"limit":3}' | split_resp 2> >(tee /tmp/nutriai_demo_code_ai_nutri >&2))"
code="$(cat /tmp/nutriai_demo_code_ai_nutri | get_code)"
echo "POST /nutrition/search -> ${code}"
echo "${resp}" | head -n 60

# Check Gemini configured (AI health returns checks.gemini_api = configured|missing)
ai_health_json="$(http GET "${AI_URL}/health" "" | split_resp 2>/dev/null || true)"
gemini_status="$(printf "%s" "$ai_health_json" | python3 -c 'import sys, json; d=json.load(sys.stdin); print(d.get("checks",{}).get("gemini_api","unknown"))' 2>/dev/null || echo "unknown")"

if [ "$gemini_status" = "configured" ]; then
  resp="$(http POST "${AI_URL}/analytics/weekly-insights?language=vi" "" -H "$AUTH_HEADER" | split_resp 2> >(tee /tmp/nutriai_demo_code_ai_insights >&2))"
  code="$(cat /tmp/nutriai_demo_code_ai_insights | get_code)"
  echo "POST /analytics/weekly-insights -> ${code}"
  echo "${resp}" | head -n 80
else
  echo "SKIP: AI weekly-insights (Gemini API key not configured; /health checks.gemini_api=${gemini_status})"
fi

echo ""
echo "============================================================"
echo "DONE. If a step fails, open Swagger docs and re-run that step:"
echo "- Backend Swagger: ${BACKEND_URL}/docs"
echo "- AI Swagger:      ${AI_URL}/docs"
echo "============================================================"
