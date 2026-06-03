from typing import Any

from fastapi import APIRouter, HTTPException

from semantic_food_api.artifact_loader import verify_artifacts
from semantic_food_api.form_generator import generate_form_definition
from semantic_food_api.models import (
    DishSummary,
    FormDefinitionResponse,
    HealthResponse,
    OrderValidationResponse,
)
from semantic_food_api.registry import get_artifacts_or_none, get_dish_or_none, list_dishes
from semantic_food_api.validator import validate_order_payload

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Simple health check used to verify that the API is running."""
    return HealthResponse(
        status="ok",
        service="semantic-food-ordering-api",
    )


@router.get("/dishes", response_model=list[DishSummary])
def get_dishes() -> list[DishSummary]:
    """List all dishes currently known by the backend."""
    return list_dishes()


@router.get("/dishes/{dish_id}", response_model=DishSummary)
def get_dish(dish_id: str) -> DishSummary:
    """Return metadata for one dish."""
    dish = get_dish_or_none(dish_id)
    if dish is None:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown dish_id '{dish_id}'. Use GET /dishes to see available dishes.",
        )
    return dish


@router.get("/dishes/{dish_id}/artifacts")
def get_dish_artifacts(dish_id: str) -> dict[str, int | str]:
    """
    Inspect whether the backend-managed JSON-LD and SHACL files for a dish
    can be loaded successfully.
    """
    artifacts = get_artifacts_or_none(dish_id)
    if artifacts is None:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown dish_id '{dish_id}'. Use GET /dishes to see available dishes.",
        )

    try:
        return verify_artifacts(artifacts)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not load semantic artifacts for dish_id '{dish_id}': {exc}",
        ) from exc


@router.get("/dishes/{dish_id}/form", response_model=FormDefinitionResponse)
def get_dish_form(dish_id: str) -> FormDefinitionResponse:
    """
    Generate a machine-readable form definition from the dish-specific SHACL shape.

    The frontend should consume this response and render form fields generically,
    without hardcoding dish-specific constraints.
    """
    dish = get_dish_or_none(dish_id)
    artifacts = get_artifacts_or_none(dish_id)

    if dish is None or artifacts is None:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown dish_id '{dish_id}'. Use GET /dishes to see available dishes.",
        )

    try:
        return generate_form_definition(dish=dish, artifacts=artifacts)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not generate form for dish_id '{dish_id}': {exc}",
        ) from exc


@router.post("/dishes/{dish_id}/orders", response_model=OrderValidationResponse)
def submit_order(dish_id: str, payload: dict[str, Any]) -> OrderValidationResponse:
    """
    Submit an order for a dish and validate it against the dish-specific SHACL shape.

    The backend remains the source of truth: even if a frontend later performs
    client-side checks, this endpoint performs authoritative SHACL validation.
    """
    artifacts = get_artifacts_or_none(dish_id)
    if artifacts is None:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown dish_id '{dish_id}'. Use GET /dishes to see available dishes.",
        )

    try:
        return validate_order_payload(
            dish_id=dish_id,
            payload=payload,
            artifacts=artifacts,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not validate order for dish_id '{dish_id}': {exc}",
        ) from exc