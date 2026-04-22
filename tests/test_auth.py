def test_register_user_success(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@test.com",
            "password": "12345678",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@test.com"
    assert data["is_active"] is True
    assert "id" in data
    assert "created_at" in data


def test_register_user_duplicate_email(client):
    payload = {
        "email": "test@test.com",
        "password": "12345678",
    }

    client.post("/api/v1/auth/register", json=payload)
    response = client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "Пользователь с таким email уже существует"
    )


def test_login_user_success(client):
    payload = {
        "email": "test@test.com",
        "password": "12345678",
    }

    client.post("/api/v1/auth/register", json=payload)
    response = client.post("/api/v1/auth/login", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_user_wrong_password(client):
    register_payload = {
        "email": "test@test.com",
        "password": "12345678",
    }

    login_payload = {
        "email": "test@test.com",
        "password": "wrongpassword",
    }

    client.post("/api/v1/auth/register", json=register_payload)
    response = client.post("/api/v1/auth/login", json=login_payload)

    assert response.status_code == 401
    assert response.json()["detail"] == "Неверный email или пароль"


def test_get_me_success(client, auth_headers):
    response = client.get("/api/v1/auth/me", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "user1@test.com"
    assert data["is_active"] is True


def test_get_me_unauthorized(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
