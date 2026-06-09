from fastapi.testclient import TestClient

from semantic_food_api.main import create_app


client = TestClient(create_app())


def test_generate_french_tacos_form() -> None:
    response = client.get("/dishes/french_tacos/form")

    assert response.status_code == 200

    form = response.json()
    schema = form["schema"]

    assert form["dish_id"] == "french_tacos"
    assert form["title"] == "French Tacos"

    assert schema["type"] == "object"
    assert "customerName" in schema["required"]
    assert "size" in schema["required"]
    assert "protein" in schema["required"]
    assert "sauce" in schema["required"]
    assert "spiceLevel" in schema["required"]

    assert schema["properties"]["size"]["enum"] == ["small", "medium", "large"]
    assert schema["properties"]["protein"]["enum"] == ["chicken", "beef", "falafel"]
    assert schema["properties"]["spiceLevel"]["minimum"] == 0
    assert schema["properties"]["spiceLevel"]["maximum"] == 3

    assert schema["properties"]["extras"]["type"] == "array"
    assert schema["properties"]["extras"]["items"]["enum"] == ["cheese", "fries", "egg"]


def test_generate_ramen_form() -> None:
    response = client.get("/dishes/ramen/form")

    assert response.status_code == 200

    form = response.json()
    schema = form["schema"]

    assert form["dish_id"] == "ramen"
    assert form["title"] == "Ramen"

    assert "customerName" in schema["required"]
    assert "broth" in schema["required"]
    assert "noodleFirmness" in schema["required"]
    assert "spiceLevel" in schema["required"]
    assert "vegetarian" in schema["required"]

    assert schema["properties"]["broth"]["enum"] == [
        "shoyu",
        "miso",
        "tonkotsu",
        "vegan",
    ]
    assert schema["properties"]["noodleFirmness"]["enum"] == [
        "soft",
        "regular",
        "firm",
    ]
    assert schema["properties"]["spiceLevel"]["minimum"] == 0
    assert schema["properties"]["spiceLevel"]["maximum"] == 5
    assert schema["properties"]["vegetarian"]["type"] == "boolean"


def test_generate_burrito_form() -> None:
    response = client.get("/dishes/burrito/form")

    assert response.status_code == 200

    form = response.json()
    schema = form["schema"]

    assert form["dish_id"] == "burrito"
    assert form["title"] == "Burrito"

    assert "customerName" in schema["required"]
    assert "rice" in schema["required"]
    assert "beans" in schema["required"]
    assert "protein" in schema["required"]
    assert "salsa" in schema["required"]
    assert "guacamole" in schema["required"]
    assert "spiceLevel" in schema["required"]

    assert schema["properties"]["rice"]["enum"] == ["white", "brown", "none"]
    assert schema["properties"]["beans"]["enum"] == ["black", "pinto", "none"]
    assert schema["properties"]["protein"]["enum"] == ["chicken", "beef", "tofu"]
    assert schema["properties"]["salsa"]["enum"] == ["mild", "medium", "hot"]

    assert schema["properties"]["guacamole"]["type"] == "boolean"
    assert schema["properties"]["spiceLevel"]["minimum"] == 0
    assert schema["properties"]["spiceLevel"]["maximum"] == 5


def test_generate_form_for_unknown_dish_returns_404() -> None:
    response = client.get("/dishes/unknown_dish/form")

    assert response.status_code == 404
    assert "Unknown dish_id" in response.json()["detail"]