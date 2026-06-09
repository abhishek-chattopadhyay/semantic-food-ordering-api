from pathlib import Path

from semantic_food_api.models import DishArtifacts, DishSummary

DATA_DIR = Path(__file__).parent / "data"


DISHES: dict[str, DishSummary] = {
    "french_tacos": DishSummary(
        id="french_tacos",
        label="French Tacos",
        description="Configurable French Tacos order with size, protein, sauce, extras, and spice level.",
    ),
    "ramen": DishSummary(
        id="ramen",
        label="Ramen",
        description="Configurable ramen order with broth, noodle firmness, toppings, and spice level.",
    ),
    "burrito": DishSummary(
        id="burrito",
        label="Burrito",
        description="Configurable burrito order with rice, beans, protein, salsa, guacamole, and spice level.",
    ),
}


DISH_ARTIFACTS: dict[str, DishArtifacts] = {
    "french_tacos": DishArtifacts(
        dish_id="french_tacos",
        jsonld_path=str(DATA_DIR / "french_tacos.jsonld"),
        shacl_path=str(DATA_DIR / "french_tacos_shape.ttl"),
        target_class="https://example.org/food#FrenchTacosOrder",
    ),
    "ramen": DishArtifacts(
        dish_id="ramen",
        jsonld_path=str(DATA_DIR / "ramen.jsonld"),
        shacl_path=str(DATA_DIR / "ramen_shape.ttl"),
        target_class="https://example.org/food#RamenOrder",
    ),
    "burrito": DishArtifacts(
        dish_id="burrito",
        jsonld_path=str(DATA_DIR / "burrito.jsonld"),
        shacl_path=str(DATA_DIR / "burrito_shape.ttl"),
        target_class="https://example.org/food#BurritoOrder",
    ),
}


def list_dishes() -> list[DishSummary]:
    """Return the list of dishes supported by the semantic backend."""
    return list(DISHES.values())


def get_dish_or_none(dish_id: str) -> DishSummary | None:
    """Return a dish by ID, or None if it is unknown."""
    return DISHES.get(dish_id)


def get_artifacts_or_none(dish_id: str) -> DishArtifacts | None:
    """Return semantic artifact paths for one dish, or None if unknown."""
    return DISH_ARTIFACTS.get(dish_id)