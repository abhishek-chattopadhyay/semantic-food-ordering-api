
---

# 8. Create `DESIGN.md`

```md
# Design Notes

## Problem interpretation

The task asks for a small food-ordering API where the backend drives the form logic using JSON-LD documents and SHACL shapes. The frontend, if present, should be generic and should not contain dish-specific ordering rules.

I interpret this as a semantic form-generation and validation problem rather than a restaurant application problem.

## Core design principle

The backend is the source of truth.

Dish-specific constraints should live in backend-managed semantic artefacts:

- JSON-LD documents describe dish/order concepts.
- SHACL shapes describe constraints such as required fields, allowed values, cardinality, and numeric ranges.
- The API exposes form definitions generated from those semantic artefacts.
- Submitted orders are validated server-side against the SHACL shapes.

## Initial scope

Implemented in the first step:

- FastAPI application skeleton
- Health endpoint
- Dish registry
- Dish listing endpoint

To be implemented next:

- JSON-LD documents for French Tacos and Ramen
- SHACL shapes for French Tacos and Ramen
- SHACL-to-form translation
- SHACL validation of submitted orders
- Structured validation errors
- Tests

## Out of scope

This prototype does not aim to implement:

- payment processing
- user accounts
- persistent order storage
- a complete SHACL-to-JSON Schema compiler
- production deployment
- a complex frontend

## Planned architecture

```text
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