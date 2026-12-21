"""
NutriAI - Demo user seed (dev/demo only)

Creates a realistic user through the public HTTP API (so it also exercises the real flows):
profile, weight-loss goal, ~8 weeks of weight history, 14 days of food logs,
today's water intake, favorite recipes and a 7-day meal plan.

Usage (backend must be running):
    python -m scripts.seed_demo_user
    API_URL=http://127.0.0.1:8000 python -m scripts.seed_demo_user

Idempotent: re-running reuses the account and skips data that already exists
(RESET=1 rebuilds the food logs).
Never run against production (the demo password is public).
"""

import json
import os
import random
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta

API = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/") + "/api/v1"
EMAIL = os.getenv("DEMO_EMAIL", "demo@nutriai.com")
PASSWORD = os.getenv("DEMO_PASSWORD", "Demo123!")  # chỉ dùng cho demo
FULL_NAME = "Nguyễn Minh Anh"
PORTION_SCALE = float(os.getenv("PORTION_SCALE", "1.35"))  # chỉnh để tổng calo ngày gần mục tiêu

# (từ khóa tìm kiếm, khối lượng gram)
MEALS = {
    "breakfast": [
        [("trứng gà", 100), ("chuối", 120)],
        [("R:cháo yến mạch", 300)],
        [("yến mạch", 50), ("sữa chua", 100)],
        [("bánh mì", 60), ("trứng gà", 60)],
    ],
    "lunch": [
        [("cơm trắng", 150), ("ức gà luộc", 120), ("súp lơ", 100)],
        [("R:ức gà luộc cơm gạo lứt", 350)],
        [("R:bún gạo lứt tôm nấm", 350)],
        [("cơm trắng", 130), ("cá thu", 120), ("cà chua", 100)],
        [("R:salad bò", 300)],
    ],
    "dinner": [
        [("cá hồi", 120), ("khoai lang", 150), ("súp lơ", 100)],
        [("R:salad rong biển", 300), ("ức gà", 100)],
        [("R:canh bí đỏ tôm", 300), ("đậu phụ", 100), ("cơm lứt", 100)],
        [("R:canh rong biển đậu hũ", 300), ("cơm lứt", 100)],
    ],
    "snack": [[("sữa chua", 100)], [("táo", 150)], [("hạt điều", 25)], [("chuối", 100)]],
}
MEAL_TIMES = {"breakfast": "07:30:00", "lunch": "12:15:00", "dinner": "19:00:00", "snack": "15:30:00"}


def call(method, path, body=None, token=None, params=None, ok=(200, 201, 204)):
    url = API + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            payload = json.loads(raw)
        except Exception:
            payload = raw.decode(errors="replace")
        if e.code in ok:
            return e.code, payload
        return e.code, payload


def login_or_register():
    status, body = call("POST", "/auth/register", {"email": EMAIL, "password": PASSWORD, "full_name": FULL_NAME})
    print(f"register: {status}")
    form = urllib.parse.urlencode({"username": EMAIL, "password": PASSWORD}).encode()
    req = urllib.request.Request(API + "/auth/token", data=form, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())["access_token"]


_food_cache = {}


def find_item(token, query):
    """Trả về (item_id, item_type). Tiền tố 'R:' = công thức, ngược lại là thực phẩm."""
    if query.startswith("R:"):
        key = query
        if key not in _food_cache:
            status, body = call("GET", "/recipes/search", token=token, params={"q": query[2:], "limit": 3})
            items = body if isinstance(body, list) else (body or {}).get("recipes", []) if status == 200 else []
            _food_cache[key] = items[0]["recipe_id"] if items else None
            if not items:
                print(f"  ! không tìm thấy công thức '{query[2:]}'")
        return _food_cache[key], "recipe"
    return find_food(token, query), "food"


def find_food(token, query):
    if query in _food_cache:
        return _food_cache[query]
    status, body = call("GET", "/foods/search", token=token, params={"q": query, "limit": 5})
    foods = (body or {}).get("foods", []) if status == 200 else []
    _food_cache[query] = foods[0]["food_id"] if foods else None
    if not foods:
        print(f"  ! không tìm thấy '{query}'")
    return _food_cache[query]


def main():
    token = login_or_register()
    today = date.today()

    # --- Hồ sơ ---
    status, _ = call(
        "PATCH",
        "/users/me/profile",
        {
            "date_of_birth": "1998-05-14",
            "gender": "female",
            "height_cm": 162,
            "activity_level": "lightly_active",
            "timezone": "Asia/Ho_Chi_Minh",
            "language": "vi",
        },
        token,
    )
    print(f"profile: {status}")

    # --- Cân nặng 8 tuần (giảm dần, có dao động nhỏ) ---
    random.seed(42)
    weights = []
    for i, weeks_ago in enumerate(range(8, -1, -1)):
        w = round(68.5 - i * 0.35 + random.uniform(-0.2, 0.2), 1)
        weights.append((today - timedelta(weeks=weeks_ago), w))
    for d, w in weights:
        call("POST", "/food-logs/weight", {"weight_kg": w, "measured_date": d.isoformat()}, token)
    print(f"weight logs: {len(weights)} (mới nhất {weights[-1][1]} kg)")

    # --- Mục tiêu giảm cân (để backend tự tính calo/macro từ hồ sơ) ---
    status, body = call("GET", "/users/me/goals/active", token=token)
    if status == 404:
        status, body = call(
            "POST",
            "/users/me/goals",
            {
                "goal_type": "weight_loss",
                "current_weight_kg": weights[-1][1],
                "target_weight_kg": 60,
                "target_date": (today + timedelta(days=100)).isoformat(),
                "dietary_preferences": ["ít tinh bột", "nhiều đạm"],
            },
            token,
        )
        print(f"goal: {status}")
    else:
        print("goal: đã có, bỏ qua")
    if isinstance(body, dict):
        print(
            "  mục tiêu:",
            body.get("daily_calorie_target"),
            "kcal | P",
            body.get("protein_target_g"),
            "C",
            body.get("carbs_target_g"),
            "F",
            body.get("fat_target_g"),
        )

    # --- Nhật ký 14 ngày ---
    rng = random.Random(7)
    created = 0
    for offset in range(14, -1, -1):
        d = today - timedelta(days=offset)
        status, existing = call("GET", "/food-logs/", token=token, params={"meal_date": d.isoformat()})
        if status == 200 and existing:
            if not os.getenv("RESET"):
                continue
            for log in existing:  # RESET=1: xóa nhật ký cũ của ngày này rồi tạo lại
                call("DELETE", f"/food-logs/{log['log_id']}", token=token)
        meals = ["breakfast", "lunch", "dinner", "snack"]
        if offset == 0:
            meals = ["breakfast", "lunch"]  # hôm nay mới ăn đến trưa
        if offset in (6, 11):
            meals = ["breakfast", "lunch", "dinner"]  # vài ngày bỏ bữa phụ cho tự nhiên
        for meal in meals:
            for query, grams in rng.choice(MEALS[meal]):
                food_id, item_type = find_item(token, query)
                if not food_id:
                    continue
                status, body = call(
                    "POST",
                    "/food-logs/",
                    {
                        "item_id": food_id,
                        "item_type": item_type,
                        "meal_type": meal,
                        "meal_date": d.isoformat(),
                        "meal_time": MEAL_TIMES[meal],
                        "portion_grams": round(grams * PORTION_SCALE),
                        "quantity": 1,
                    },
                    token,
                )
                if status in (200, 201):
                    created += 1
                else:
                    print(f"  ! log '{query}' lỗi {status}: {str(body)[:120]}")
    print(f"food logs mới: {created}")

    # --- Nước uống hôm nay ---
    status, water = call("GET", "/chat/water-summary", token=token)
    if status == 200 and water.get("total_water_ml", 0) == 0:
        for ml in (250, 500, 250, 250):
            call("POST", "/chat/water-log", {"amount_ml": ml}, token)
        print("water: 1250 ml")

    # --- Công thức yêu thích ---
    status, recipes = call("GET", "/recipes", token=token, params={"limit": 6, "verified_only": "true"})
    if status == 200:
        for r in recipes[:5]:
            call("POST", f"/recipes/{r['recipe_id']}/favorite", {}, token)
        print("favorites: 5")

    # --- Kế hoạch ăn 7 ngày ---
    status, plans = call("GET", "/meal-plans", token=token)
    if status == 200 and not (plans.get("meal_plans") if isinstance(plans, dict) else plans):
        status, body = call(
            "POST", "/meal-plans/generate", token=token, params={"plan_name": "Tuần giảm cân nhẹ nhàng", "days": 7}
        )
        print(f"meal plan: {status}" + ("" if status in (200, 201) else f" {str(body)[:150]}"))
    else:
        print("meal plan: đã có, bỏ qua")

    print(f"\nXong. Đăng nhập: {EMAIL} / {PASSWORD}")


if __name__ == "__main__":
    if os.getenv("ENVIRONMENT", "").lower() == "production":
        print("REFUSED: demo seed is for dev/demo only.")
        sys.exit(1)
    main()
