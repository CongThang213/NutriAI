import json
import threading
import time
from types import SimpleNamespace

import pytest
from PIL import Image

from app.config import settings
from app.services.chat_service import ChatService
from app.services.function_calling_tools import (
    FunctionCallingTools,
    WRITE_TOOL_NAMES,
    get_active_tools,
)
from app.services.vision_service import VisionService


class _FakeRetrieval:
    def search(self, query, top_k=3, score_threshold=0.35):
        return [{"title": "Phở bò", "content": "Phở bò khoảng 450 kcal.", "score": 0.9}]


def _make_chat_service_stub():
    svc = object.__new__(ChatService)
    svc.retrieval = _FakeRetrieval()
    svc.function_tools = FunctionCallingTools(svc.retrieval)
    return svc


# ==========================================
# 1. Chat async offload, timeout=20, request_options, fallback
# ==========================================

@pytest.mark.asyncio
async def test_chat_generate_content_runs_in_thread_with_request_timeout():
    svc = _make_chat_service_stub()
    caller_thread = threading.get_ident()
    seen = {}

    class FakeModel:
        def generate_content(self, *args, **kwargs):
            seen["thread"] = threading.get_ident()
            seen["request_options"] = kwargs.get("request_options")
            return SimpleNamespace(text="ok")

    resp = await svc._call_generate_content(FakeModel(), "hello")
    assert resp.text == "ok"
    assert seen["thread"] != caller_thread
    assert seen["request_options"] == {"timeout": 20.0}
    assert svc.GEMINI_CHAT_TIMEOUT_SECONDS == 20.0


@pytest.mark.asyncio
async def test_chat_answer_question_falls_back_on_timeout():
    svc = _make_chat_service_stub()

    class SlowModel:
        def generate_content(self, *args, **kwargs):
            time.sleep(0.2)
            return SimpleNamespace(text="too late")

    svc.model = SlowModel()
    svc.GEMINI_CHAT_TIMEOUT_SECONDS = 0.05

    result = await svc.answer_question("Phở bò có bao nhiêu calo?")
    assert "Phở bò" in result["answer"]
    assert "error" in result


# ==========================================
# 2. Write tools disabled when ENABLE_AI_WRITE_TOOLS=False
# ==========================================

def test_write_tools_disabled_in_declarations_and_map(monkeypatch):
    monkeypatch.setattr(settings, "ENABLE_AI_WRITE_TOOLS", False)

    active_names = {d["name"] for d in get_active_tools()["function_declarations"]}
    assert active_names.isdisjoint(WRITE_TOOL_NAMES)
    assert "search_food" in active_names

    tools = FunctionCallingTools(_FakeRetrieval())
    fn_map = tools.get_function_map()
    assert set(fn_map.keys()).isdisjoint(WRITE_TOOL_NAMES)
    assert "search_food" in fn_map


@pytest.mark.asyncio
async def test_write_tool_blocked_at_execution_and_prompt_warns_model(monkeypatch):
    monkeypatch.setattr(settings, "ENABLE_AI_WRITE_TOOLS", False)
    svc = _make_chat_service_stub()

    prompt = svc._build_function_calling_prompt("Tôi vừa ăn 1 tô phở", None, has_auth_token=True)
    assert "disabled" in prompt.lower()
    assert "never claim" in prompt.lower()

    called_write_impl = False

    async def fake_log_food(**kwargs):
        nonlocal called_write_impl
        called_write_impl = True
        return {"success": True}

    monkeypatch.setattr(svc.function_tools, "log_food", fake_log_food)

    fake_part = SimpleNamespace(
        function_call=SimpleNamespace(name="log_food", args={"food_name": "phở"}),
        text="",
    )
    fake_response = SimpleNamespace(
        candidates=[SimpleNamespace(content=SimpleNamespace(parts=[fake_part]))],
        text="",
    )

    class FakeToolModel:
        def generate_content(self, *args, **kwargs):
            return fake_response

    svc.model_with_tools = FakeToolModel()
    result = await svc.answer_with_functions("Tôi vừa ăn 1 tô phở")
    assert called_write_impl is False
    assert result["function_result"]["success"] is False
    assert "disabled" in result["function_result"]["error"].lower()


# ==========================================
# 3. Vision raw cache (prefix v2), DB re-enrichment, and dynamic timeouts
# ==========================================

class _FakeRedis:
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def setex(self, key, ttl, value):
        self.data[key] = value


def test_vision_timeouts_and_cache_prefix(tmp_path):
    svc = object.__new__(VisionService)
    assert svc.MAX_TOTAL_PROCESSING_SECONDS == 25.0
    assert svc.GEMINI_CALL_TIMEOUT_SECONDS == 20
    assert svc._remaining_call_timeout(time.time() + 100) == 20.0
    assert 1.0 <= svc._remaining_call_timeout(time.time() + 3.5) <= 3.6

    img_path = tmp_path / "sample.jpg"
    Image.new("RGB", (64, 64), color="green").save(img_path, format="JPEG")
    key = svc._get_cache_key(img_path, user_hint="pho bo")
    assert key.startswith("vision:raw:v2:")


def test_vision_save_to_cache_checks_needs_retry_on_enriched_result():
    svc = object.__new__(VisionService)
    svc.redis_client = _FakeRedis()

    raw_snapshot = {
        "is_food": True,
        "food_name": "pho bo",
        "food_type": "recipe",
        "components": ["bánh phở", "thịt bò"],
        "description": "Tô phở bò",
        "confidence": 0.9,
        "database_match": {"item_id": "old"},
        "portion_presets": [{"preset_id": "p1"}],
    }

    # Case 1: enriched result says needs_retry=True -> must NOT cache
    svc._save_to_cache("vision:raw:v2:k1", raw_snapshot, eligibility_result={"is_food": True, "needs_retry": True})
    assert "vision:raw:v2:k1" not in svc.redis_client.data

    # Case 2: enriched result is valid -> caches ONLY raw fields (no DB fields)
    svc._save_to_cache("vision:raw:v2:k2", raw_snapshot, eligibility_result={"is_food": True, "needs_retry": False})
    stored = json.loads(svc.redis_client.data["vision:raw:v2:k2"])
    assert stored["food_name"] == "pho bo"
    assert "database_match" not in stored
    assert "portion_presets" not in stored
    assert "alternatives" not in stored


@pytest.mark.asyncio
async def test_vision_cache_hit_reflects_updated_backend_name_and_calories(tmp_path):
    svc = object.__new__(VisionService)
    svc.redis_client = _FakeRedis()
    svc.active_model_name = "fake-gemini"

    img_path = tmp_path / "pho.jpg"
    Image.new("RGB", (64, 64), color="red").save(img_path, format="JPEG")

    gemini_calls = 0

    class FakeVisionModel:
        def generate_content(self, *args, **kwargs):
            nonlocal gemini_calls
            gemini_calls += 1
            payload = {
                "is_food": True,
                "food_name": "Phở bò",
                "food_type": "recipe",
                "components": ["bánh phở", "thịt bò"],
                "description": "Một tô phở bò",
                "confidence": 0.92,
            }
            text = json.dumps(payload, ensure_ascii=False)
            return SimpleNamespace(
                text=text,
                candidates=[
                    SimpleNamespace(
                        finish_reason="STOP",
                        content=SimpleNamespace(parts=[SimpleNamespace(text=text)]),
                    )
                ],
            )

    svc.model = FakeVisionModel()
    svc._ensure_model = lambda: None

    catalog_state = {"name_vi": "Phở bò cũ", "calories_per_serving": 450.0}

    async def fake_search(*args, **kwargs):
        return [{
            "item_type": "recipe",
            "item_id": "r-1",
            "name_vi": catalog_state["name_vi"],
            "calories_per_serving": catalog_state["calories_per_serving"],
            "match_score": 0.95,
        }]

    async def fake_presets(item_type, item_id):
        return [{
            "preset_id": "p-1",
            "size_label": "medium",
            "grams": 500,
            "is_default": True,
            "sort_order": 1,
            "item_type": "recipe",
            "recipe_id": item_id,
            "recipe_name": catalog_state["name_vi"],
        }]

    svc._search_food_in_backend = fake_search
    svc._get_portion_presets = fake_presets

    # Call 1: cache miss
    res1 = await svc.analyze_food_image(img_path)
    assert gemini_calls == 1
    assert res1["from_cache"] is False
    assert res1["database_match"]["name_vi"] == "Phở bò cũ"
    assert res1["database_match"]["calories_per_serving"] == 450.0

    # Admin updates recipe name & calories in backend
    catalog_state["name_vi"] = "Phở bò mới"
    catalog_state["calories_per_serving"] = 520.0

    # Call 2: cache hit -> Gemini NOT called again, but DB data IS fresh
    res2 = await svc.analyze_food_image(img_path)
    assert gemini_calls == 1
    assert res2["from_cache"] is True
    assert res2["food_name"] == "Phở bò mới"
    assert res2["database_match"]["name_vi"] == "Phở bò mới"
    assert res2["database_match"]["calories_per_serving"] == 520.0
    assert res2["portion_presets"][0]["recipe_name"] == "Phở bò mới"
