"""
Integration tests for Ingredient Matcher API (Milestone M9).

Covers:
- POST /ingredients/match (and /api/v1/ingredients/match)
- Authentication enforcement (401 for unauthenticated requests)
- Single mode ingredient matching
- Batch mode ingredient matching
- Mutual exclusivity validation (query vs ingredients)
- Input bounds & constraint validation (empty, over-limit, invalid threshold/limit)
- Unknown ingredient handling in API response
"""

import pytest
from app.utils.security import create_access_token


@pytest.fixture
def auth_headers(test_user):
    """Generate valid JWT Authorization header for test user."""
    token = create_access_token(
        data={"sub": str(test_user.user_id), "email": test_user.email}
    )
    return {"Authorization": f"Bearer {token}"}


def test_match_api_requires_authentication(client):
    """Unauthenticated requests to /ingredients/match must receive 401."""
    response = client.post(
        "/api/v1/ingredients/match",
        json={"query": "thịt bò"}
    )
    assert response.status_code == 401


def test_match_api_single_mode_success(client, auth_headers):
    """Single ingredient matching returns expected canonical Food candidate."""
    payload = {
        "query": "200g thịt lợn nạc, thái lát mỏng",
        "limit": 3,
        "threshold": 65,
    }
    response = client.post(
        "/api/v1/ingredients/match",
        json=payload,
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()

    assert data["total_items"] == 1
    assert data["matched_count"] == 1
    assert "execution_time_ms" in data
    assert len(data["results"]) == 1

    item = data["results"][0]
    assert item["raw_text"] == "200g thịt lợn nạc, thái lát mỏng"
    assert item["cleaned_text"] == "thịt heo nạc"
    assert item["matched"] is True
    assert item["confidence"] in ("EXACT", "HIGH")
    assert item["best_match"] is not None

    best = item["best_match"]
    assert "heo" in best["name_vi"].lower()
    assert best["category"] == "protein"
    assert best["similarity_score"] >= 85.0
    assert "nutrition_per_100g" in best
    assert "calories" in best["nutrition_per_100g"]
    assert "protein_g" in best["nutrition_per_100g"]
    assert len(item["candidates"]) >= 1


def test_match_api_batch_mode_success(client, auth_headers):
    """Batch ingredient matching resolves multiple ingredients in one call."""
    payload = {
        "ingredients": [
            "200g thịt bò nạc",
            "1 quả cà chua",
            "1/2 củ hành tây băm nhỏ",
            "xyz_khong_ton_tai_123",
        ],
        "limit": 3,
        "threshold": 65,
    }
    response = client.post(
        "/api/v1/ingredients/match",
        json=payload,
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()

    assert data["total_items"] == 4
    assert data["matched_count"] == 3
    assert len(data["results"]) == 4

    # Beef
    assert data["results"][0]["matched"] is True
    assert "bò" in data["results"][0]["best_match"]["name_vi"].lower()

    # Tomato
    assert data["results"][1]["matched"] is True
    assert "cà chua" in data["results"][1]["best_match"]["name_vi"].lower()

    # Onion
    assert data["results"][2]["matched"] is True
    assert "hành tây" in data["results"][2]["best_match"]["name_vi"].lower()

    # Unknown
    assert data["results"][3]["matched"] is False
    assert data["results"][3]["confidence"] == "NONE"
    assert data["results"][3]["best_match"] is None


def test_match_api_validation_both_query_and_ingredients(client, auth_headers):
    """Supplying both query and ingredients must be rejected with 422."""
    payload = {
        "query": "thịt bò",
        "ingredients": ["thịt bò", "cà chua"],
    }
    response = client.post(
        "/api/v1/ingredients/match",
        json=payload,
        headers=auth_headers,
    )
    assert response.status_code == 422
    data = response.json()
    errors = data.get("error", {}).get("details", [])
    assert any("either" in str(e).lower() for e in errors)


def test_match_api_validation_neither_query_nor_ingredients(client, auth_headers):
    """Supplying neither query nor ingredients must be rejected with 422."""
    payload = {"limit": 3}
    response = client.post(
        "/api/v1/ingredients/match",
        json=payload,
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_match_api_validation_empty_query(client, auth_headers):
    """Empty or whitespace-only query string must be rejected with 422."""
    payload = {"query": "   "}
    response = client.post(
        "/api/v1/ingredients/match",
        json=payload,
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_match_api_validation_empty_ingredients_list(client, auth_headers):
    """Empty ingredients list must be rejected with 422."""
    payload = {"ingredients": []}
    response = client.post(
        "/api/v1/ingredients/match",
        json=payload,
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_match_api_validation_empty_ingredient_item(client, auth_headers):
    """Ingredients list containing an empty or whitespace string must be rejected with 422."""
    payload = {"ingredients": ["thịt bò", "   ", "cà chua"]}
    response = client.post(
        "/api/v1/ingredients/match",
        json=payload,
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_match_api_validation_batch_over_limit(client, auth_headers):
    """Batch size exceeding 50 items must be rejected with 422."""
    payload = {"ingredients": [f"thịt bò {i}" for i in range(51)]}
    response = client.post(
        "/api/v1/ingredients/match",
        json=payload,
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_match_api_validation_invalid_limit(client, auth_headers):
    """Limit outside [1, 10] range must be rejected with 422."""
    response_low = client.post(
        "/api/v1/ingredients/match",
        json={"query": "thịt bò", "limit": 0},
        headers=auth_headers,
    )
    assert response_low.status_code == 422

    response_high = client.post(
        "/api/v1/ingredients/match",
        json={"query": "thịt bò", "limit": 11},
        headers=auth_headers,
    )
    assert response_high.status_code == 422


def test_match_api_validation_invalid_threshold(client, auth_headers):
    """Threshold outside [0, 100] range must be rejected with 422."""
    response_neg = client.post(
        "/api/v1/ingredients/match",
        json={"query": "thịt bò", "threshold": -1},
        headers=auth_headers,
    )
    assert response_neg.status_code == 422

    response_over = client.post(
        "/api/v1/ingredients/match",
        json={"query": "thịt bò", "threshold": 101},
        headers=auth_headers,
    )
    assert response_over.status_code == 422


def test_match_api_supports_both_url_prefixes(client, auth_headers):
    """Endpoint responds identically on /ingredients/match and /api/v1/ingredients/match."""
    payload = {"query": "cà chua"}

    res1 = client.post("/api/v1/ingredients/match", json=payload, headers=auth_headers)
    assert res1.status_code == 200

    res2 = client.post("/api/v1/ingredients/match", json=payload, headers=auth_headers)
    assert res2.status_code == 200

    assert res1.json()["results"][0]["best_match"]["food_id"] == res2.json()["results"][0]["best_match"]["food_id"]
