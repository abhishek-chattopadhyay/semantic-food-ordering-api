DESIGN — Semantic Food Ordering API
===================================

Design notes explaining semantic artefacts, SHACL validation, form generation, frontend separation, extensibility, and limitations.

Problem interpretation
----------------------

The task asks for a small food-ordering API where the backend drives form logic using JSON-LD documents and SHACL shapes. The frontend, if present, should be generic and should not contain dish-specific ordering rules.

I interpret this as a **semantic form-generation and validation problem** rather than a restaurant application problem.

Core design principle
---------------------

The backend is the source of truth.

Dish-specific constraints live in backend-managed semantic artefacts: JSON-LD documents describe dish/order concepts, SHACL shapes define constraints, the API exposes generated form definitions, and submitted orders are validated server-side.

Implemented scope
-----------------

*   FastAPI application, health endpoint, and dish registry.
*   JSON-LD documents and SHACL shapes for French Tacos, Ramen, and Burrito.
*   Semantic artefact loading and inspection endpoint.
*   SHACL-to-form schema generation endpoint.
*   Backend SHACL validation and structured validation errors.
*   Minimal generic frontend.
*   Automated tests.

Out of scope
------------

*   Payment processing, user accounts, persistent order storage, production deployment, and a complex frontend.
*   A complete SHACL-to-JSON Schema compiler.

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

JSON-LD modelling choices
-------------------------

The JSON-LD files provide lightweight semantic descriptions of each dish/order concept. They define a compact context that maps JSON field names such as `customerName`, `protein`, or `spiceLevel` to semantic properties in `https://example.org/food#`.

The JSON-LD documents are intentionally simple. The goal is not to create a complete food ontology, but to demonstrate how form-relevant domain concepts can be represented as machine-readable semantic artefacts.

SHACL modelling choices
-----------------------

SHACL shapes define the authoritative constraints for each dish. The implemented shapes use `sh:NodeShape`, `sh:targetClass`, `sh:property`, `sh:path`, `sh:name`, `sh:description`, `sh:minCount`, `sh:maxCount`, `sh:datatype`, `sh:in`, `sh:minInclusive`, `sh:maxInclusive`, and `sh:message`.

RDF literal equality can be sensitive to datatypes. The prototype therefore uses explicit `xsd:string` values in `sh:in` lists to match typed literals generated from JSON payloads.

SHACL-to-form translation
-------------------------

The endpoint `GET /dishes/{dish_id}/form` translates a scoped subset of SHACL into a JSON-schema-like form definition.

*   `sh:path` becomes field names.
*   `sh:name` and `sh:description` become labels and help text.
*   `sh:datatype` maps to JSON scalar types.
*   `sh:minCount` controls required fields.
*   `sh:maxCount` helps distinguish single-value from multi-value fields.
*   `sh:in` becomes enumerated choices.
*   `sh:minInclusive` and `sh:maxInclusive` become numeric ranges.

This is intentionally not a complete SHACL-to-JSON Schema compiler. The implementation focuses on constraints that map cleanly to common form controls and are sufficient for the French Tacos, Ramen, and Burrito examples.

Validation flow
---------------

1.  The backend identifies the selected dish.
2.  The registry resolves the corresponding target RDF class and SHACL shape file.
3.  The submitted JSON payload is converted into an RDF graph.
4.  The order node receives an `rdf:type` matching the dish target class.
5.  Each JSON field is mapped to a `food:` property.
6.  `pySHACL` validates the data graph against the dish-specific shape.
7.  The API returns a success response or structured validation errors.

Validation assumptions
----------------------

The prototype supports flat JSON payloads containing strings, integers, booleans, and lists of strings. A production system would need a richer mapping layer for nested objects, language-tagged strings, units, quantities, and controlled identifiers.

Separation of concerns
----------------------

The backend loads JSON-LD/SHACL files, generates form definitions, and validates orders. The frontend only requests forms, renders fields, submits user input, and displays validation results.

Minimal frontend
----------------

The frontend calls `GET /dishes`, retrieves generated form definitions, renders form controls, submits payloads, and displays backend validation results. Frontend-side constraints are usability hints only; backend SHACL validation remains authoritative.

Extensibility demonstration: Burrito
------------------------------------

Burrito was added as a third dish to test whether a new dish could be supported without adding dish-specific frontend logic. It was added through a JSON-LD document, SHACL shape, and registry entry.

The existing frontend automatically discovered Burrito through `GET /dishes` and rendered the generated form returned by `GET /dishes/burrito/form`.

Testing strategy
----------------

The test suite checks API resources, SHACL-derived form generation, valid submissions, invalid submissions, missing required fields, unknown dishes, and Burrito extensibility.

The Burrito tests verify the extensibility claim by checking that a third dish can be discovered, rendered as a generated form, and validated through the same backend pipeline.

Relevance beyond food ordering
------------------------------

Although the example domain is food ordering, the pattern generalizes to research infrastructure. The same architecture can support metadata-driven submission forms, FAIR model documentation workflows, and semantic validation pipelines where domain constraints are explicit, reusable, and machine-actionable.

Limitations
-----------

*   The SHACL-to-form translator supports only a scoped subset of SHACL.
*   The generated schema is JSON-schema-like, not a full JSON Forms implementation.
*   The current RDF conversion supports only simple flat JSON payloads.
*   No persistent storage, authentication, authorization, or production deployment configuration is included.

Future improvements
-------------------

*   Support nested objects and repeated groups.
*   Generate richer JSON Forms-compatible UI schema.
*   Support multilingual labels and descriptions.
*   Add Docker/devcontainer support and CI checks.
*   Support versioned semantic artefacts and OpenAPI examples.

Use of AI assistance
--------------------

AI assistance was used for brainstorming, code-structure suggestions, and review support. Implementation choices, scoping, testing, and final validation were reviewed manually.

Generated for the Semantic Food Ordering API prototype.