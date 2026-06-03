from __future__ import annotations

from typing import Any

from rdflib import BNode, Graph, Literal, Namespace, RDF, URIRef
from rdflib.collection import Collection
from rdflib.namespace import XSD

from semantic_food_api.artifact_loader import load_shacl_graph
from semantic_food_api.models import DishArtifacts, DishSummary, FormDefinitionResponse

SH = Namespace("http://www.w3.org/ns/shacl#")


SUPPORTED_SHACL_CONSTRAINTS = [
    "sh:path",
    "sh:name",
    "sh:description",
    "sh:datatype",
    "sh:minCount",
    "sh:maxCount",
    "sh:in",
    "sh:minInclusive",
    "sh:maxInclusive",
]


def generate_form_definition(
    *,
    dish: DishSummary,
    artifacts: DishArtifacts,
) -> FormDefinitionResponse:
    """
    Generate a frontend-consumable form definition from a dish-specific SHACL shape.

    This is intentionally a scoped SHACL-to-JSON-Schema-style translator. It supports
    the constraints used by this prototype rather than attempting to implement the full
    SHACL specification.
    """
    shacl_graph = load_shacl_graph(artifacts.shacl_path)
    node_shape = _find_node_shape_for_target_class(shacl_graph, artifacts.target_class)

    if node_shape is None:
        raise ValueError(f"No SHACL NodeShape found for target class {artifacts.target_class}")

    required_fields: list[str] = []
    properties: dict[str, Any] = {}
    ui_schema: dict[str, Any] = {}

    for property_shape in shacl_graph.objects(node_shape, SH.property):
        field = _property_shape_to_field(shacl_graph, property_shape)

        field_name = field["field_name"]
        properties[field_name] = field["json_schema"]
        ui_schema[field_name] = field["ui_schema"]

        if field["required"]:
            required_fields.append(field_name)

    schema: dict[str, Any] = {
        "type": "object",
        "title": dish.label,
        "description": dish.description,
        "required": required_fields,
        "properties": properties,
        "additionalProperties": False,
    }

    return FormDefinitionResponse(
        dish_id=dish.id,
        title=dish.label,
        description=dish.description,
        schema=schema,
        ui_schema=ui_schema,
        supported_shacl_constraints=SUPPORTED_SHACL_CONSTRAINTS,
    )


def _find_node_shape_for_target_class(graph: Graph, target_class: str) -> URIRef | BNode | None:
    """Find the SHACL NodeShape targeting a specific RDF class."""
    target_class_uri = URIRef(target_class)

    for shape in graph.subjects(RDF.type, SH.NodeShape):
        if (shape, SH.targetClass, target_class_uri) in graph:
            return shape

    return None


def _property_shape_to_field(graph: Graph, property_shape: URIRef | BNode) -> dict[str, Any]:
    """Convert a SHACL property shape into JSON-schema-like and UI-schema-like definitions."""
    path = graph.value(property_shape, SH.path)
    if path is None:
        raise ValueError("Encountered SHACL property shape without sh:path.")

    field_name = _field_name_from_uri(path)

    name = _literal_to_str(graph.value(property_shape, SH.name)) or _humanize_field_name(field_name)
    description = _literal_to_str(graph.value(property_shape, SH.description))
    datatype = graph.value(property_shape, SH.datatype)

    min_count = _literal_to_int(graph.value(property_shape, SH.minCount))
    max_count = _literal_to_int(graph.value(property_shape, SH.maxCount))

    enum_values = _extract_shacl_in_values(graph, property_shape)
    minimum = _literal_to_number(graph.value(property_shape, SH.minInclusive))
    maximum = _literal_to_number(graph.value(property_shape, SH.maxInclusive))

    json_schema: dict[str, Any] = {
        "title": name,
    }

    if description:
        json_schema["description"] = description

    # If maxCount is not 1 and enum values exist, treat it as an array of enum values.
    # This is useful for fields such as extras and toppings.
    if max_count != 1 and enum_values:
        json_schema["type"] = "array"
        json_schema["items"] = {
            "type": "string",
            "enum": enum_values,
        }
        json_schema["uniqueItems"] = True
    else:
        json_schema["type"] = _json_type_from_xsd_datatype(datatype)

        if enum_values:
            json_schema["enum"] = enum_values

        if minimum is not None:
            json_schema["minimum"] = minimum

        if maximum is not None:
            json_schema["maximum"] = maximum

    ui_schema = _ui_schema_for_field(json_schema=json_schema, enum_values=enum_values)

    return {
        "field_name": field_name,
        "required": min_count is not None and min_count >= 1,
        "json_schema": json_schema,
        "ui_schema": ui_schema,
    }


def _extract_shacl_in_values(graph: Graph, property_shape: URIRef | BNode) -> list[Any]:
    """Extract values from a SHACL sh:in RDF list."""
    sh_in_node = graph.value(property_shape, SH["in"])
    if sh_in_node is None:
        return []

    values = []
    for item in Collection(graph, sh_in_node):
        if isinstance(item, Literal):
            values.append(item.toPython())
        else:
            values.append(str(item))

    return values


def _json_type_from_xsd_datatype(datatype: URIRef | BNode | None) -> str:
    """Map common XSD datatypes to JSON Schema scalar types."""
    if datatype == XSD.integer:
        return "integer"

    if datatype in {XSD.decimal, XSD.float, XSD.double}:
        return "number"

    if datatype == XSD.boolean:
        return "boolean"

    return "string"


def _ui_schema_for_field(*, json_schema: dict[str, Any], enum_values: list[Any]) -> dict[str, Any]:
    """Generate simple UI hints for a generic form renderer."""
    if json_schema.get("type") == "array":
        return {
            "ui:widget": "checkboxes",
        }

    if enum_values:
        return {
            "ui:widget": "select",
        }

    if json_schema.get("type") == "integer":
        return {
            "ui:widget": "number",
        }

    if json_schema.get("type") == "boolean":
        return {
            "ui:widget": "checkbox",
        }

    return {
        "ui:widget": "text",
    }


def _field_name_from_uri(uri: Any) -> str:
    """Convert a URI such as https://example.org/food#spiceLevel into spiceLevel."""
    uri_str = str(uri)

    if "#" in uri_str:
        return uri_str.rsplit("#", maxsplit=1)[-1]

    return uri_str.rsplit("/", maxsplit=1)[-1]


def _humanize_field_name(field_name: str) -> str:
    """Convert a camelCase field name into a simple label."""
    chars: list[str] = []

    for char in field_name:
        if char.isupper():
            chars.append(" ")
        chars.append(char)

    return "".join(chars).strip().capitalize()


def _literal_to_str(value: Any) -> str | None:
    """Convert an RDF literal into a string."""
    if value is None:
        return None

    return str(value)


def _literal_to_int(value: Any) -> int | None:
    """Convert an RDF literal into an integer."""
    if value is None:
        return None

    return int(value.toPython())


def _literal_to_number(value: Any) -> int | float | None:
    """Convert an RDF numeric literal into a Python number."""
    if value is None:
        return None

    python_value = value.toPython()

    if isinstance(python_value, int | float):
        return python_value

    try:
        return int(python_value)
    except ValueError:
        return float(python_value)