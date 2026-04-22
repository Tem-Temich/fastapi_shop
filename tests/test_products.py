from decimal import Decimal


def test_create_product_requires_auth(client):
    response = client.post(
        "/api/v1/products/",
        json={
            "name": "iPhone 15",
            "description": "Смартфон Apple",
            "price": "99990.00",
            "stock": 5,
        },
    )

    assert response.status_code == 401


def test_create_product_success(client, auth_headers):
    response = client.post(
        "/api/v1/products/",
        headers=auth_headers,
        json={
            "name": "iPhone 15",
            "description": "Смартфон Apple",
            "price": "99990.00",
            "stock": 5,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "iPhone 15"
    assert data["description"] == "Смартфон Apple"
    assert Decimal(str(data["price"])) == Decimal("99990.00")
    assert data["stock"] == 5
    assert "id" in data


def test_get_products_list(client, auth_headers):
    client.post(
        "/api/v1/products/",
        headers=auth_headers,
        json={
            "name": "iPhone 15",
            "description": "Смартфон Apple",
            "price": "99990.00",
            "stock": 5,
        },
    )

    client.post(
        "/api/v1/products/",
        headers=auth_headers,
        json={
            "name": "PlayStation 5",
            "description": "Игровая приставка Sony",
            "price": "64990.00",
            "stock": 3,
        },
    )

    response = client.get("/api/v1/products/")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["name"] in ["iPhone 15", "PlayStation 5"]
    assert data[1]["name"] in ["iPhone 15", "PlayStation 5"]


def test_get_product_by_id(client, auth_headers):
    create_response = client.post(
        "/api/v1/products/",
        headers=auth_headers,
        json={
            "name": "iPhone 15",
            "description": "Смартфон Apple",
            "price": "99990.00",
            "stock": 5,
        },
    )

    product_id = create_response.json()["id"]

    response = client.get(f"/api/v1/products/{product_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == product_id
    assert data["name"] == "iPhone 15"


def test_get_product_not_found(client):
    response = client.get("/api/v1/products/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Товар не найден"
