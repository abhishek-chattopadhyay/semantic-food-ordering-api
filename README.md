README — Semantic Food Ordering API
===================================

Repository documentation for the completed SHACL/JSON-LD-driven food ordering prototype.

Overview
--------

**Semantic Food Ordering API** is a small prototype for the SDSC Software Research & Development Engineer task. It demonstrates a backend-driven form architecture where dish-specific ordering logic is represented using **JSON-LD documents** and **SHACL shapes**.

The backend exposes generated form definitions and validates submitted orders server-side. The frontend is intentionally minimal and generic: it displays what the backend provides and does not contain dish-specific form logic.

Features
--------

*   FastAPI backend with OpenAPI documentation.
*   Backend-managed JSON-LD documents for dish/order concepts.
*   Backend-managed SHACL shapes for required fields, allowed values, datatypes, cardinality, and numeric constraints.
*   Machine-readable form generation from SHACL.
*   Backend SHACL validation using `pySHACL`.
*   Structured validation errors for invalid submitted orders.
*   Minimal generic frontend served by FastAPI.
*   Automated tests for API behavior, form generation, and validation.
*   Optional third dish, Burrito, added to demonstrate extensibility through semantic artefacts.

Architecture
------------

    JSON-LD documents + SHACL shapes
                ↓
    Backend registry and loaders
                ↓
    SHACL-to-form-schema translator
                ↓
    GET /dishes/{dish_id}/form
                ↓
    Generic frontend or API client
                ↓
    POST /dishes/{dish_id}/orders
                ↓
    Backend SHACL validation
                ↓
    Structured success or validation errors

Project structure
-----------------

    semantic-food-ordering-api/
    ├── README.md
    ├── DESIGN.md
    ├── SCOPE.md
    ├── pyproject.toml
    ├── frontend/
    │   └── index.html
    ├── src/
    │   └── semantic_food_api/
    │       ├── main.py
    │       ├── api.py
    │       ├── artifact_loader.py
    │       ├── form_generator.py
    │       ├── models.py
    │       ├── registry.py
    │       ├── validator.py
    │       └── data/
    │           ├── french_tacos.jsonld
    │           ├── french_tacos_shape.ttl
    │           ├── ramen.jsonld
    │           ├── ramen_shape.ttl
    │           ├── burrito.jsonld
    │           └── burrito_shape.ttl
    ├── examples/
    │   ├── valid_french_tacos_order.json
    │   ├── invalid_french_tacos_order.json
    │   ├── valid_ramen_order.json
    │   ├── invalid_ramen_order.json
    │   ├── valid_burrito_order.json
    │   └── invalid_burrito_order.json
    └── tests/
        ├── test_api_basic.py
        ├── test_form_generation.py
        └── test_validation.py

Setup
-----

    python -m venv .venv
    source .venv/bin/activate
    pip install -e ".[dev]"

Run the API
-----------

    uvicorn semantic_food_api.main:app --reload

API documentation:

    http://127.0.0.1:8000/docs

Minimal frontend:

    http://127.0.0.1:8000/

API endpoints
-------------

Endpoint

Purpose

`GET /health`

Check whether the API is running.

`GET /dishes`

List available dishes.

`GET /dishes/{dish_id}`

Return metadata for one dish.

`GET /dishes/{dish_id}/artifacts`

Verify that backend-managed JSON-LD and SHACL files can be loaded.

`GET /dishes/{dish_id}/form`

Generate a machine-readable form definition from the dish-specific SHACL shape.

`POST /dishes/{dish_id}/orders`

Submit an order and validate it against the dish-specific SHACL shape.

Example requests
----------------

### List dishes

    curl http://127.0.0.1:8000/dishes

### Inspect semantic artefacts

    curl http://127.0.0.1:8000/dishes/french_tacos/artifacts
    curl http://127.0.0.1:8000/dishes/ramen/artifacts
    curl http://127.0.0.1:8000/dishes/burrito/artifacts

### Generate forms

    curl http://127.0.0.1:8000/dishes/french_tacos/form
    curl http://127.0.0.1:8000/dishes/ramen/form
    curl http://127.0.0.1:8000/dishes/burrito/form

### Validate valid orders

    curl -X POST http://127.0.0.1:8000/dishes/french_tacos/orders \
      -H "Content-Type: application/json" \
      -d @examples/valid_french_tacos_order.json
    
    curl -X POST http://127.0.0.1:8000/dishes/ramen/orders \
      -H "Content-Type: application/json" \
      -d @examples/valid_ramen_order.json
    
    curl -X POST http://127.0.0.1:8000/dishes/burrito/orders \
      -H "Content-Type: application/json" \
      -d @examples/valid_burrito_order.json

### Validate invalid orders

    curl -X POST http://127.0.0.1:8000/dishes/french_tacos/orders \
      -H "Content-Type: application/json" \
      -d @examples/invalid_french_tacos_order.json
    
    curl -X POST http://127.0.0.1:8000/dishes/ramen/orders \
      -H "Content-Type: application/json" \
      -d @examples/invalid_ramen_order.json
    
    curl -X POST http://127.0.0.1:8000/dishes/burrito/orders \
      -H "Content-Type: application/json" \
      -d @examples/invalid_burrito_order.json

Minimal frontend
----------------

The minimal frontend is available at `http://127.0.0.1:8000/`. It fetches available dishes, retrieves generated form definitions, renders fields generically, submits payloads, and displays backend SHACL validation results.

The frontend intentionally contains no dish-specific form logic. Dish-specific constraints remain in backend-managed JSON-LD and SHACL artefacts.

Extensibility demonstration
---------------------------

Burrito was added as a third dish by introducing `burrito.jsonld`, `burrito_shape.ttl`, a registry entry, example payloads, and tests.

The frontend required no dish-specific changes. It discovers Burrito through `GET /dishes` and renders its form through `GET /dishes/burrito/form`.

Run tests
---------

The project includes tests for API health, dish listing, form generation, valid and invalid validation, missing fields, unknown dishes, and Burrito extensibility.

    pytest
    ruff check .

Assumptions and limitations
---------------------------

*   The prototype supports a scoped subset of SHACL, not the full SHACL specification.
*   The generated form schema is JSON-schema-like and designed for this prototype.
*   There is no persistence, authentication, payment handling, or production deployment.
*   Frontend-side constraints are usability hints only; backend SHACL validation is authoritative.

Future improvements
-------------------

*   Support a richer JSON Forms-compatible schema and UI schema.
*   Add Docker or devcontainer support.
*   Add GitHub Actions for tests and linting.
*   Support nested objects, quantities, units, and controlled identifiers.
*   Add persistent order storage and versioned semantic artefacts.

Use of AI assistance
--------------------

AI assistance was used for brainstorming the project structure, reviewing documentation wording, and checking implementation ideas. Implementation choices, scoping, testing, and final behavior were reviewed manually.

Generated for the Semantic Food Ordering API prototype.