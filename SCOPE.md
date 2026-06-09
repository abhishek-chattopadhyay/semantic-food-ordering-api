SCOPE — Semantic Food Ordering API
==================================

Scope summary for the completed task submission, including implemented features, deliberate limitations, and future improvements.

Purpose
-------

This document summarizes the scope of the SHACL/JSON-LD-driven food ordering API prototype. The goal was to build a small but complete vertical slice demonstrating backend-driven semantic form generation and backend SHACL validation.

Implemented
-----------

*   FastAPI backend.
*   JSON-LD and SHACL artefacts for French Tacos and Ramen.
*   Optional third dish, Burrito, to demonstrate extensibility.
*   Endpoint to list available dishes.
*   Endpoint to inspect backend-managed semantic artefacts.
*   Endpoint to generate form definitions from SHACL shapes.
*   Endpoint to submit and validate filled-in orders.
*   Structured validation errors returned by the backend.
*   Minimal generic frontend that renders backend-generated forms.
*   Automated tests for API behavior, form generation, validation, and Burrito extensibility.
*   README and design documentation.

Deliberately limited
--------------------

*   The SHACL-to-form translator supports a scoped subset of SHACL.
*   The frontend is intentionally minimal and generic.
*   The service does not persist orders.
*   The project does not include authentication, payment, or deployment infrastructure.
*   The JSON-LD model is intentionally lightweight and not a full food ontology.

Reasoning
---------

The task is best interpreted as an architecture and validation exercise rather than a restaurant application. The project therefore focuses on making domain constraints explicit, machine-readable, reusable, and enforceable by the backend.

Within the timebox, I prioritized a clean vertical slice over feature breadth: semantic artefacts, generated forms, backend validation, structured errors, tests, and a minimal frontend.

Extensibility check
-------------------

Burrito was added as a third dish to test whether the architecture could support a new dish without adding dish-specific frontend logic.

The frontend discovers Burrito through `GET /dishes`, retrieves its generated form through `GET /dishes/burrito/form`, and submits orders through the same validation endpoint pattern.

What I would improve with more time
-----------------------------------

*   Implement a richer SHACL-to-JSON Forms translator.
*   Add Docker or devcontainer support for reproducible development environments.
*   Add GitHub Actions for linting and tests.
*   Add OpenAPI examples for each endpoint.
*   Support nested objects, repeated groups, units, and controlled identifiers.
*   Add persistence for submitted orders and validation reports.
*   Support multilingual labels and help text in the generated forms.

Generated for the Semantic Food Ordering API prototype.