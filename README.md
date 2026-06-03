# Semantic Food Ordering API

A small prototype for the SDSC Software Research & Development Engineer task.

The project demonstrates a backend-driven form architecture where dish-specific ordering logic is represented using JSON-LD documents and SHACL shapes. The backend will expose generated form definitions and validate submitted orders server-side.

## Current status

Step 1 implements the initial FastAPI project skeleton:

- `GET /health`
- `GET /dishes`
- `GET /dishes/{dish_id}`

Upcoming steps will add:

- JSON-LD dish documents
- SHACL shapes
- SHACL-to-form schema generation
- backend validation with pySHACL
- structured validation errors
- tests
- optional minimal frontend

## Setup

Create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate