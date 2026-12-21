"""Upload endpoints: admin-only access and real image validation."""
import base64

import pytest

from app.utils.security import create_access_token

PNG_1X1 = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


def _auth(user):
    return {"Authorization": f"Bearer {create_access_token({'sub': str(user.user_id)})}"}


@pytest.fixture(autouse=True)
def _tmp_upload_dir(tmp_path, monkeypatch):
    from app.routes import uploads

    monkeypatch.setattr(uploads, "UPLOAD_DIR", tmp_path)


def _upload(client, headers, content, name="a.png", ctype="image/png"):
    return client.post(
        "/api/v1/uploads/food-image",
        headers=headers,
        files={"file": (name, content, ctype)},
    )


def test_food_image_requires_authentication(client):
    assert _upload(client, {}, PNG_1X1).status_code == 401


def test_food_image_forbidden_for_regular_user(client, test_user):
    assert _upload(client, _auth(test_user), PNG_1X1).status_code == 403


def test_admin_can_upload_real_png(client, test_superuser):
    response = _upload(client, _auth(test_superuser), PNG_1X1)
    assert response.status_code == 200
    assert response.json()["image_url"].startswith("/static/uploads/foods/")


def test_fake_image_rejected_by_magic_bytes(client, test_superuser):
    response = _upload(client, _auth(test_superuser), b"<script>alert(1)</script>")
    assert response.status_code == 400


def test_extension_not_allowed(client, test_superuser):
    response = _upload(client, _auth(test_superuser), PNG_1X1, name="a.svg", ctype="image/svg+xml")
    assert response.status_code == 400


def test_empty_file_rejected(client, test_superuser):
    assert _upload(client, _auth(test_superuser), b"").status_code == 400


def test_delete_and_stats_are_admin_only(client, test_user):
    headers = _auth(test_user)
    assert client.delete("/api/v1/uploads/image/x.png", headers=headers).status_code == 403
    assert client.get("/api/v1/uploads/stats", headers=headers).status_code == 403


def test_delete_rejects_path_traversal(client, test_superuser):
    response = client.delete("/api/v1/uploads/image/..", headers=_auth(test_superuser))
    assert response.status_code in (400, 404)
