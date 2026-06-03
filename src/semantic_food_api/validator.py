from __future__ import annotations

from typing import Any
from uuid import uuid4

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, URIRef
from rdflib.namespace import XSD

from semantic_food_api.artifact_loader import load_shacl_graph
from semantic_food_api.models import DishArtifacts, OrderValidationResponse, ValidationErrorDetail

FOOD = Namespace("https://example.org/food#")


def validate_order_payload(
    *,
    dish_id: str,
    payload: dict[str, Any],
    artifacts: DishArtifacts,
) -> OrderValidationResponse:
    """
    Validate a submitted order payload against the dish-specific SHACL shape.

    The submitted JSON payload is converted into a small RDF graph:
    - one order instance;
    - rdf:type set to the dish target class;
    - one RDF property per submitted field.

    The resulting graph is validated against the SHACL graph for that dish.
    """
    data_graph = _payload_to_graph(payload=payload, target_class=artifacts.target_class)
    shacl_graph = load_shacl_graph(artifacts.shacl_path)

    conforms, results_graph, _results_text = validate(
        data_graph=data_graph,
        shacl_graph=shacl_graph,
        inference="rdfs",
        abort_on_first=False,
        allow_infos=True,
        allow_warnings=True,
        meta_shacl=False,
        advanced=True,
        js=False,
    )

    if conforms:
        return OrderValidationResponse(
            valid=True,
            dish_id=dish_id,
            message="Order is valid.",
            errors=[],
        )

    errors = _extract_validation_errors(results_graph=results_graph, payload=payload)

    return OrderValidationResponse(
        valid=False,
        dish_id=dish_id,
        message="Order failed SHACL validation.",
        errors=errors,
    )


def _payload_to_graph(payload: dict[str, Any], target_class: str) -> Graph:
    """Convert a submitted order payload into an RDF graph."""
    graph = Graph()
    graph.bind("food", FOOD)

    order_uri = URIRef(f"https://example.org/order/{uuid4()}")
    graph.add((order_uri, RDF.type, URIRef(target_class)))

    for field_name, value in payload.items():
        predicate = FOOD[field_name]

        if isinstance(value, list):
            for item in value:
                graph.add((order_uri, predicate, _to_literal(item)))
        else:
            graph.add((order_uri, predicate, _to_literal(value)))

    return graph


def _to_literal(value: Any) -> Literal:
    """Convert Python primitive values into RDF literals."""
    if isinstance(value, bool):
        return Literal(value, datatype=XSD.boolean)

    if isinstance(value, int):
        return Literal(value, datatype=XSD.integer)

    if isinstance(value, float):
        return Literal(value, datatype=XSD.decimal)

    return Literal(str(value), datatype=XSD.string)


def _extract_validation_errors(
    *,
    results_graph: Graph,
    payload: dict[str, Any],
) -> list[ValidationErrorDetail]:
    """
    Extract structured validation errors from the SHACL validation report.

    This parser intentionally extracts a small, practical subset:
    - sh:resultPath as field;
    - sh:resultMessage as message;
    - submitted value from the original payload when possible.
    """
    SH = Namespace("http://www.w3.org/ns/shacl#")
    errors: list[ValidationErrorDetail] = []

    for result in results_graph.subjects(RDF.type, SH.ValidationResult):
        path = results_graph.value(result, SH.resultPath)
        message = results_graph.value(result, SH.resultMessage)
        value = results_graph.value(result, SH.value)

        field = _field_name_from_path(path) if path is not None else None

        submitted_value = payload.get(field) if field is not None else None

        # For some SHACL failures, such as datatype mismatches, the submitted RDF value
        # may be more informative than the original JSON payload lookup.
        if submitted_value is None and value is not None:
            submitted_value = str(value)

        errors.append(
            ValidationErrorDetail(
                field=field,
                message=str(message) if message is not None else "Validation failed.",
                value=submitted_value,
            )
        )

    return errors


def _field_name_from_path(path: Any) -> str | None:
    """Convert a SHACL result path URI into a compact field name."""
    if path is None:
        return None

    path_str = str(path)

    if "#" in path_str:
        return path_str.rsplit("#", maxsplit=1)[-1]

    return path_str.rsplit("/", maxsplit=1)[-1]