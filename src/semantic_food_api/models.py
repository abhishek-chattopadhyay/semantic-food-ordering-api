from typing import Any

from pydantic import BaseModel, Field


class DishSummary(BaseModel):
    """Public summary of a configurable dish."""

    id: str = Field(..., description="Stable dish identifier used in API paths.")
    label: str = Field(..., description="Human-readable dish name.")
    description: str = Field(..., description="Short description of the dish configuration.")


class DishArtifacts(BaseModel):
    """Backend semantic artifact paths for one dish."""

    dish_id: str
    jsonld_path: str
    shacl_path: str
    target_class: str


class HealthResponse(BaseModel):
    """Health-check response."""

    status: str
    service: str


class ValidationErrorDetail(BaseModel):
    """Structured validation error returned to API clients."""

    field: str | None = Field(default=None, description="Field that failed validation, if available.")
    message: str = Field(..., description="Human-readable validation message.")
    value: Any | None = Field(default=None, description="Invalid submitted value, if available.")


class OrderValidationResponse(BaseModel):
    """Response returned after validating a submitted order."""

    valid: bool
    dish_id: str
    message: str
    errors: list[ValidationErrorDetail] = Field(default_factory=list)


class FormDefinitionResponse(BaseModel):
    """Machine-readable form definition generated from a dish-specific SHACL shape."""

    dish_id: str
    title: str
    description: str
    schema: dict[str, Any]
    ui_schema: dict[str, Any]
    supported_shacl_constraints: list[str]