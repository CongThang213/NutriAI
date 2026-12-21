"""Admin edit/delete for foods and recipes."""
from decimal import Decimal
from uuid import uuid4

from app.models.food import Food
from app.models.recipe import Recipe
from app.utils.security import create_access_token


def _auth(user):
    return {"Authorization": f"Bearer {create_access_token({'sub': str(user.user_id)})}"}


def _food(db):
    f = Food(name_vi="Món pytest sửa", category="protein", calories_per_100g=Decimal("100"),
             protein_per_100g=Decimal("1"), carbs_per_100g=Decimal("1"),
             fat_per_100g=Decimal("1"), is_verified=True)
    db.add(f)
    db.commit()
    return f


def test_admin_updates_food(client, db_session, test_superuser):
    f = _food(db_session)
    r = client.patch(f"/api/v1/foods/{f.food_id}", headers=_auth(test_superuser),
                     json={"calories_per_100g": 250, "is_verified": False})
    assert r.status_code == 200, r.text
    assert r.json()["calories_per_100g"] == 250
    assert r.json()["is_verified"] is False
    assert r.json()["name_vi"] == "Món pytest sửa"


def test_update_food_rejects_null_required_and_unknown(client, db_session, test_superuser):
    f = _food(db_session)
    r = client.patch(f"/api/v1/foods/{f.food_id}", headers=_auth(test_superuser),
                     json={"name_vi": None})
    assert r.status_code == 422
    r = client.patch(f"/api/v1/foods/{uuid4()}", headers=_auth(test_superuser),
                     json={"name_vi": "x"})
    assert r.status_code == 404


def test_regular_user_cannot_update_or_delete_food(client, db_session, test_user):
    f = _food(db_session)
    assert client.patch(f"/api/v1/foods/{f.food_id}", headers=_auth(test_user),
                        json={"name_vi": "hack"}).status_code == 403
    assert client.delete(f"/api/v1/foods/{f.food_id}", headers=_auth(test_user)).status_code == 403


def test_admin_soft_deletes_food_and_it_disappears(client, db_session, test_superuser):
    f = _food(db_session)
    fid = f.food_id
    assert client.delete(f"/api/v1/foods/{fid}", headers=_auth(test_superuser)).status_code == 204
    assert client.get(f"/api/v1/foods/{fid}", headers=_auth(test_superuser)).status_code == 404
    listed = client.get("/api/v1/foods?verified_only=false&page_size=100",
                        headers=_auth(test_superuser)).json()
    assert all(x["food_id"] != str(fid) for x in listed["foods"])
    assert client.delete(f"/api/v1/foods/{fid}", headers=_auth(test_superuser)).status_code == 404


def test_admin_can_edit_and_delete_recipe_without_owner(client, db_session, test_superuser, test_user):
    r = Recipe(name_vi="Công thức mồ côi pytest", category="main", created_by=None, is_public=True, is_verified=False,
               servings=1, instructions="x")
    db_session.add(r)
    db_session.commit()
    rid = r.recipe_id
    assert client.patch(f"/api/v1/recipes/{rid}", headers=_auth(test_user),
                        json={"name_vi": "hack"}).status_code == 403
    ok = client.patch(f"/api/v1/recipes/{rid}", headers=_auth(test_superuser),
                      json={"name_vi": "Đã sửa pytest"})
    assert ok.status_code == 200, ok.text
    assert ok.json()["name_vi"] == "Đã sửa pytest"
    assert client.delete(f"/api/v1/recipes/{rid}", headers=_auth(test_user)).status_code == 403
    assert client.delete(f"/api/v1/recipes/{rid}", headers=_auth(test_superuser)).status_code == 204
