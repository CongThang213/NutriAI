def test_error_contract_unauthorized(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    payload = response.json()
    assert payload["detail"]
    assert "error" in payload
    assert payload["error"]["code"] == "HTTP_401"
    assert payload["error"]["path"] == "/api/v1/auth/me"


def test_error_contract_validation_error_shape(client):
    response = client.post("/api/v1/auth/login", json={})

    assert response.status_code == 422
    payload = response.json()
    assert payload["detail"] == "Invalid request payload or query parameters"
    assert payload["error"]["code"] == "REQUEST_VALIDATION_ERROR"
    assert payload["error"]["path"] == "/api/v1/auth/login"
    assert isinstance(payload["error"]["details"], list)