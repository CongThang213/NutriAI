import pytest
from fastapi import HTTPException

from app.utils.dependencies import require_admin


@pytest.mark.asyncio
async def test_require_admin_blocks_non_admin(test_user):
    with pytest.raises(HTTPException) as exc_info:
        await require_admin(current_user=test_user)

    assert exc_info.value.status_code == 403
    assert "Admin access required" in exc_info.value.detail


@pytest.mark.asyncio
async def test_require_admin_allows_admin(test_superuser):
    result = await require_admin(current_user=test_superuser)
    assert result.user_id == test_superuser.user_id


def test_create_recipe_route_requires_auth(client):
    response = client.post(
        "/api/v1/recipes",
        json={
            "name_vi": "No Auth Recipe",
            "category": "Main dish",
            "servings": 1,
            "ingredients": [
                {
                    "ingredient_name": "Chicken",
                    "quantity": 100,
                    "unit": "gram"
                }
            ],
            "instructions": "Cook"
        },
    )

    assert response.status_code == 401
