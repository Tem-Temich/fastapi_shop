from decimal import Decimal


def create_product(client, headers, name, description, price, stock):
    response = client.post(
        "/api/v1/products/",
        headers=headers,
        json={
            "name": name,
            "description": description,
            "price": str(price),
            "stock": stock,
        },
    )
    return response.json()


def test_create_order_success_and_reduce_stock(client, auth_headers):
    product_1 = create_product(
        client,
        auth_headers,
        "iPhone 15",
        "Смартфон Apple",
        Decimal("99990.00"),
        5,
    )
    product_2 = create_product(
        client,
        auth_headers,
        "PlayStation 5",
        "Игровая приставка Sony",
        Decimal("64990.00"),
        3,
    )

    response = client.post(
        "/api/v1/orders/",
        headers=auth_headers,
        json={
            "items": [
                {"product_id": product_1["id"], "quantity": 2},
                {"product_id": product_2["id"], "quantity": 1},
            ]
        },
    )

    assert response.status_code == 201
    data = response.json()

    assert data["status"] == "created"
    assert data["user_id"] > 0
    assert len(data["items"]) == 2
    assert Decimal(str(data["total_amount"])) == Decimal("264970.00")

    product_1_after = client.get(f"/api/v1/products/{product_1['id']}")
    product_2_after = client.get(f"/api/v1/products/{product_2['id']}")

    assert product_1_after.status_code == 200
    assert product_2_after.status_code == 200
    assert product_1_after.json()["stock"] == 3
    assert product_2_after.json()["stock"] == 2


def test_create_order_not_enough_stock(client, auth_headers):
    product = create_product(
        client,
        auth_headers,
        "iPhone 15",
        "Смартфон Apple",
        Decimal("99990.00"),
        1,
    )

    response = client.post(
        "/api/v1/orders/",
        headers=auth_headers,
        json={
            "items": [
                {"product_id": product["id"], "quantity": 2},
            ]
        },
    )

    assert response.status_code == 400
    assert "Недостаточно товара" in response.json()["detail"]


def test_create_order_with_nonexistent_product(client, auth_headers):
    response = client.post(
        "/api/v1/orders/",
        headers=auth_headers,
        json={
            "items": [
                {"product_id": 999, "quantity": 1},
            ]
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Товар с id=999 не найден"


def test_get_my_orders_only_for_current_user(client, auth_headers):
    product = create_product(
        client,
        auth_headers,
        "iPhone 15",
        "Смартфон Apple",
        Decimal("99990.00"),
        5,
    )

    client.post(
        "/api/v1/orders/",
        headers=auth_headers,
        json={
            "items": [
                {"product_id": product["id"], "quantity": 1},
            ]
        },
    )

    second_user_register = {
        "email": "user2@test.com",
        "password": "12345678",
    }
    client.post("/api/v1/auth/register", json=second_user_register)
    second_login_response = client.post(
        "/api/v1/auth/login",
        json=second_user_register,
    )
    second_token = second_login_response.json()["access_token"]
    second_headers = {"Authorization": f"Bearer {second_token}"}

    response_first_user = client.get("/api/v1/orders/my", headers=auth_headers)
    response_second_user = client.get(
        "/api/v1/orders/my",
        headers=second_headers,
    )

    assert response_first_user.status_code == 200
    assert response_second_user.status_code == 200
    assert len(response_first_user.json()) == 1
    assert len(response_second_user.json()) == 0


def test_create_order_requires_auth(client):
    response = client.post(
        "/api/v1/orders/",
        json={
            "items": [
                {"product_id": 1, "quantity": 1},
            ]
        },
    )

    assert response.status_code == 401
