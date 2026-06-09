from fastapi.testclient import TestClient

from semantic_food_api.main import create_app


client = TestClient(create_app())


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "semantic-food-ordering-api",
    }


def test_list_dishes() -> None:
    response = client.get("/dishes")

    assert response.status_code == 200

    dishes = response.json()
    dish_ids = {dish["id"] for dish in dishes}

    assert "french_tacos" in dish_ids
    assert "ramen" in dish_ids
    assert "burrito" in dish_ids


def test_get_unknown_dish_returns_404() -> None:
    response = client.get("/dishes/unknown_dish")

    assert response.status_code == 404
    assert "Unknown dish_id" in response.json()["detail"]