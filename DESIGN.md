DESIGN — Semantic Food Ordering API
===================================

Design notes explaining the semantic backend, SHACL validation, form generation, frontend separation, and limitations.

Problem interpretation
----------------------

The task asks for a small food-ordering API where the backend drives form logic using JSON-LD documents and SHACL shapes. The frontend, if present, should be generic and should not contain dish-specific ordering rules.

I interpret this as a **semantic form-generation and validation problem** rather than a restaurant application problem.

Core design principle
---------------------

The backend is the source of truth.

Dish-specific constraints live in backend-managed semantic artefacts:

*   JSON-LD documents describe dish/order concepts.
*   SHACL shapes describe constraints such as required fields, allowed values, cardinality, datatypes, and numeric ranges.
*   The API exposes form definitions generated from those semantic artefacts.
*   Submitted orders are validated server-side against the SHACL shapes.

Implemented scope
-----------------

*   FastAPI application skeleton.
*   Health endpoint.
*   Dish registry.
*   Dish listing endpoint.
*   JSON-LD documents for French Tacos and Ramen.
*   SHACL shapes for French Tacos and Ramen.
*   Semantic artefact loading and inspection endpoint.
*   SHACL-to-form schema generation endpoint.
*   Backend SHACL validation for submitted orders.
*   Structured validation errors.
*   Minimal generic frontend.
*   Automated tests.

Out of scope
------------

*   Payment processing.
*   User accounts.
*   Persistent order storage.
*   A complete SHACL-to-JSON Schema compiler.
*   Production deployment.
*   A complex frontend.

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

The JSON-LD files provide lightweight semantic descriptions of each dish/order concept. They define a compact context that maps JSON field names such as `customerName`, `protein`, or `spiceLevel` to semantic properties in the example namespace `https://example.org/food#`.

The JSON-LD documents are intentionally simple. The goal is not to create a complete food ontology, but to demonstrate how form-relevant domain concepts can be represented as machine-readable semantic artefacts.

SHACL modelling choices
-----------------------

SHACL shapes define the authoritative constraints for each dish. The implemented shapes use a small practical subset of SHACL:

*   `sh:NodeShape` and `sh:targetClass` to identify the relevant order type.
*   `sh:property` and `sh:path` to define fields.
*   `sh:name` and `sh:description` for labels and help text.
*   `sh:minCount` and `sh:maxCount` for required fields and cardinality.
*   `sh:datatype` for scalar type constraints.
*   `sh:in` for allowed values.
*   `sh:minInclusive` and `sh:maxInclusive` for numeric ranges.
*   `sh:message` for human-readable validation feedback.

RDF literal equality can be sensitive to datatypes. The prototype therefore uses explicit `xsd:string` values in `sh:in` lists to match typed literals generated from JSON payloads.

SHACL-to-form translation
-------------------------

The endpoint `GET /dishes/{dish_id}/form` translates a scoped subset of SHACL into a JSON-schema-like form definition.

The current translator supports:

*   `sh:path` for field names;
*   `sh:name` for field labels;
*   `sh:description` for help text;
*   `sh:datatype` for JSON type mapping;
*   `sh:minCount` for required fields;
*   `sh:maxCount` for single-value versus multi-value interpretation;
*   `sh:in` for enumerated choices;
*   `sh:minInclusive` and `sh:maxInclusive` for numeric ranges.

This is intentionally not a complete SHACL-to-JSON Schema compiler. SHACL is more expressive than the form schema needed for this prototype. The implementation focuses on constraints that map cleanly to common form controls and are sufficient for the French Tacos and Ramen examples.

Validation flow
---------------

Submitted JSON orders are converted into RDF graphs before validation.

1.  The backend identifies the selected dish.
2.  The dish registry resolves the corresponding target RDF class and SHACL shape file.
3.  The submitted JSON payload is converted into an RDF graph.
4.  The order node receives an `rdf:type` matching the dish target class.
5.  Each submitted JSON field is mapped to a `food:` property.
6.  `pySHACL` validates the data graph against the dish-specific shape.
7.  The API returns either a success response or structured validation errors.

The backend is the authoritative validation layer. A frontend may later render constraints for usability, but it should not be trusted as the source of truth.

Current validation assumptions
------------------------------

The prototype currently supports simple JSON payloads containing:

*   strings;
*   integers;
*   booleans;
*   lists of strings.

These values are mapped to RDF literals. This is sufficient for the current dish examples, but a production system would need a richer mapping layer for nested objects, language-tagged strings, units, quantities, and controlled identifiers.

Separation of concerns
----------------------

Dish-specific field definitions and constraints are not hardcoded in the frontend. They are represented in backend-managed semantic artefacts.

The backend is responsible for:

*   loading JSON-LD and SHACL files;
*   generating a form definition;
*   validating submitted orders.

A frontend is responsible only for:

*   requesting the form definition;
*   rendering fields based on the returned schema;
*   submitting user input;
*   displaying validation results.

This separation allows a new dish to be added by introducing new semantic artefacts and registering them in the backend, without changing frontend form logic.

Minimal frontend
----------------

The prototype includes a minimal static frontend served by FastAPI.

The frontend is intentionally generic. It does not contain dish-specific form definitions or constraints. Instead, it:

1.  calls `GET /dishes` to discover available dishes;
2.  calls `GET /dishes/{dish_id}/form` to retrieve the generated form definition;
3.  renders form controls based on the returned schema and UI hints;
4.  submits the collected payload to `POST /dishes/{dish_id}/orders`;
5.  displays the backend SHACL validation result.

Frontend-side constraints, such as numeric minimum and maximum values, are treated only as usability hints. The authoritative validation remains the backend SHACL validation.

Testing strategy
----------------

The test suite focuses on the core architectural claims of the prototype:

1.  The API exposes the expected resources.
2.  Form definitions are generated from SHACL artefacts.
3.  Valid submitted orders pass backend SHACL validation.
4.  Invalid submitted orders return structured errors.
5.  Missing required fields are detected.
6.  Unknown dishes are handled explicitly.

The tests intentionally verify behavior through the public API rather than only testing internal helper functions. This reflects the intended use of the service: a frontend or API client should be able to retrieve form definitions and submit orders without knowing the dish-specific rules.

Relevance beyond food ordering
------------------------------

Although the example domain is food ordering, the pattern generalizes to research infrastructure. The same architecture can support metadata-driven submission forms, FAIR model documentation workflows, and semantic validation pipelines where domain constraints should be explicit, reusable, and machine-actionable.

Limitations
-----------

*   The SHACL-to-form translator supports only a scoped subset of SHACL.
*   The generated schema is JSON-schema-like, not a full JSON Forms implementation.
*   The current RDF conversion supports only simple flat JSON payloads.
*   No persistent storage is implemented.
*   No authentication or authorization is implemented.
*   No production deployment configuration is included yet.

Future improvements
-------------------

*   Add a third dish only through new JSON-LD and SHACL artefacts to demonstrate extensibility.
*   Support nested objects and repeated groups.
*   Generate richer JSON Forms-compatible UI schema.
*   Support multilingual labels and descriptions.
*   Add Docker or devcontainer support.
*   Add CI checks for tests and linting.
*   Support versioned semantic artefacts.
*   Expose OpenAPI examples and validation reports.

Use of AI assistance
--------------------

AI assistance was used for brainstorming, code-structure suggestions, and review support. Implementation choices, scoping, testing, and final validation were reviewed manually.

Generated for the Semantic Food Ordering API prototype.