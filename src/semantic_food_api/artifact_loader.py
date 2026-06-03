from pathlib import Path

from rdflib import Graph

from semantic_food_api.models import DishArtifacts


def load_jsonld_graph(path: str | Path) -> Graph:
    """Load a JSON-LD document as an RDF graph."""
    graph = Graph()
    graph.parse(str(path), format="json-ld")
    return graph


def load_shacl_graph(path: str | Path) -> Graph:
    """Load a SHACL Turtle file as an RDF graph."""
    graph = Graph()
    graph.parse(str(path), format="turtle")
    return graph


def verify_artifacts(artifacts: DishArtifacts) -> dict[str, int | str]:
    """Load semantic artefacts and return a small diagnostic summary."""
    jsonld_graph = load_jsonld_graph(artifacts.jsonld_path)
    shacl_graph = load_shacl_graph(artifacts.shacl_path)

    return {
        "dish_id": artifacts.dish_id,
        "jsonld_triples": len(jsonld_graph),
        "shacl_triples": len(shacl_graph),
        "target_class": artifacts.target_class,
    }