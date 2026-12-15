from fastapi.testclient import TestClient

from main import app


def test_product_lifecycle():
    with TestClient(app) as client:
        create_response = client.post(
            "/products",
            json={
                "name": "Test Mouse",
                "description": "Test device",
                "price": "25.50",
                "stock": 10
            }
        )

        assert create_response.status_code == 201

        product = create_response.json()
        product_id = product["id"]

        read_response = client.get(
            f"/products/{product_id}"
        )

        assert read_response.status_code == 200
        assert read_response.json()["name"] == "Test Mouse"

        update_response = client.patch(
            f"/products/{product_id}",
            json={"stock": 5}
        )

        assert update_response.status_code == 200
        assert update_response.json()["stock"] == 5

        delete_response = client.delete(
            f"/products/{product_id}"
        )

        assert delete_response.status_code == 204

        missing_response = client.get(
            f"/products/{product_id}"
        )

        assert missing_response.status_code == 404


def test_negative_price_rejected():
    with TestClient(app) as client:
        response = client.post(
            "/products",
            json={
                "name": "Invalid Product",
                "price": "-10.00",
                "stock": 1
            }
        )

        assert response.status_code == 422
