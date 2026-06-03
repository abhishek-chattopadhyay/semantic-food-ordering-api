from fastapi.testclient import TestClient

from semantic_food_api.main import create_app


client = TestClient(create_app())


def test_valid_french_tacos_order_passes_validation() -> None:
    payload = {
        "customerName": "Abhishek",
        "size": "medium",
        "protein": "falafel",
        "sauce": "garlic",
        "extras": ["cheese", "fries"],
        "spiceLevel": 2,
    }

    response = client.post("/dishes/french_tacos/orders", json=payload)

    assert response.status_code == 200

    result = response.json()
    assert result["valid"] is True
    assert result["dish_id"] == "french_tacos"
    assert result["errors"] == []


def test_invalid_french_tacos_order_returns_structured_errors() -> None:
    payload = {
        "customerName": "Abhishek",
        "size": "extra-large",
        "protein": "paneer",
        "sauce": "garlic",
        "extras": ["cheese"],
        "spiceLevel": 9,
    }

    response = client.post("/dishes/french_tacos/orders", json=payload)

    assert response.status_code == 200

    result = response.json()
    assert result["valid"] is False
    assert result["dish_id"] == "french_tacos"
    assert len(result["errors"]) >= 3

    error_fields = {error["field"] for error in result["errors"]}

    assert "size" in error_fields
    assert "protein" in error_fields
    assert "spiceLevel" in error_fields


def test_missing_required_french_tacos_field_fails_validation() -> None:
    payload = {
        "size": "medium",
        "protein": "falafel",
        "sauce": "garlic",
        "spiceLevel": 2,
    }

    response = client.post("/dishes/french_tacos/orders", json=payload)

    assert response.status_code == 200

    result = response.json()
    assert result["valid"] is False

    error_fields = {error["field"] for error in result["errors"]}
    assert "customerName" in error_fields


def test_valid_ramen_order_passes_validation() -> None:
    payload = {
        "customerName": "Abhishek",
        "broth": "miso",
        "noodleFirmness": "firm",
        "toppings": ["egg", "nori"],
        "spiceLevel": 3,
        "vegetarian": False,
    }

    response = client.post("/dishes/ramen/orders", json=payload)

    assert response.status_code == 200

    result = response.json()
    assert result["valid"] is True
    assert result["dish_id"] == "ramen"
    assert result["errors"] == []


def test_invalid_ramen_order_returns_structured_errors() -> None:
    payload = {
        "customerName": "Abhishek",
        "broth": "carbonara",
        "noodleFirmness": "extra-firm",
        "toppings": ["egg"],
        "spiceLevel": 99,
        "vegetarian": False,
    }

    response = client.post("/dishes/ramen/orders", json=payload)

    assert response.status_code == 200

    result = response.json()
    assert result["valid"] is False
    assert result["dish_id"] == "ramen"

    error_fields = {error["field"] for error in result["errors"]}

    assert "broth" in error_fields
    assert "noodleFirmness" in error_fields
    assert "spiceLevel" in error_fields


def test_order_for_unknown_dish_returns_404() -> None:
    payload = {
        "customerName": "Abhishek",
    }

    response = client.post("/dishes/unknown_dish/orders", json=payload)

    assert response.status_code == 404
    assert "Unknown dish_id" in response.json()["detail"]