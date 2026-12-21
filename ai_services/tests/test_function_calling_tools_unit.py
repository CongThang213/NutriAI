import pytest

from app.services.function_calling_tools import FunctionCallingTools, _normalize_backend_api_base


class DummyRetrieval:
    def search(self, query: str, top_k: int, score_threshold: float):
        return []


@pytest.fixture
def tools() -> FunctionCallingTools:
    return FunctionCallingTools(DummyRetrieval())


def test_convert_amount_to_grams_known_unit(tools: FunctionCallingTools):
    assert tools._convert_amount_to_grams(2, "bowl") == 800.0


def test_convert_amount_to_grams_unknown_unit_defaults_serving(tools: FunctionCallingTools):
    assert tools._convert_amount_to_grams(1.5, "unknown") == 150.0


def test_normalize_backend_api_base_appends_api_v1_when_missing():
    assert _normalize_backend_api_base("http://backend:8000") == "http://backend:8000/api/v1"


def test_normalize_backend_api_base_keeps_existing_api_v1():
    assert _normalize_backend_api_base("http://backend:8000/api/v1") == "http://backend:8000/api/v1"


def test_expand_food_search_queries_with_alias_map():
    queries = FunctionCallingTools._expand_food_search_queries("pho")
    assert "pho" in queries
    assert any("phở" in q for q in queries)


@pytest.mark.asyncio
async def test_log_food_requires_auth(tools: FunctionCallingTools):
    result = await tools.log_food("pho bo", 1, "bowl", "lunch")

    assert result["success"] is False
    assert result["status_code"] == 401


@pytest.mark.asyncio
async def test_adjust_goal_rejects_invalid_goal_type(tools: FunctionCallingTools):
    result = await tools.adjust_goal("invalid_goal", 1234, user_token="token")

    assert result["success"] is False
    assert result["status_code"] == 400


@pytest.mark.asyncio
async def test_get_progress_insight_rejects_unsupported_timeframe(tools: FunctionCallingTools):
    result = await tools.get_progress_insight("invalid_timeframe", user_token="token")

    assert result["success"] is False
    assert result["status_code"] == 400
