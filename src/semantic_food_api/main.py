from fastapi import FastAPI

from semantic_food_api.api import router


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Semantic Food Ordering API",
        description=(
            "Prototype API where dish-specific form logic is driven by "
            "backend-managed JSON-LD documents and SHACL shapes."
        ),
        version="0.1.0",
    )

    app.include_router(router)
    return app


app = create_app()