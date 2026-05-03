# pylint: disable=missing-module-docstring
from pyshacl import validate
from src.utils.paths import ontology_path, shacl_shapes_path, sparql_query_path
from src.utils.loader import (
    graph_loader,
    sparql_query_loader,
    querier,
    query_results_processor,
)

if __name__ == "__main__":
    print("Start Validation")

    # Define file paths for the validation ontology and SHACL shapes, relative to the project root
    data_graph = graph_loader(ontology_path / "synthetic_test_cases.ttl", "turtle")
    inference_shapes_graph = graph_loader(shacl_shapes_path / "shapes.ttl", "turtle")

    # Perform SHACL Rule execution
    # latest documentation see https://pypi.org/project/pyshacl/

    # validation_results consists of a 3-tuple:
    #   1) conforms (bool): defining wthether or not data_graph conforms to inference_shapes_graph
    #   2) results_graph (Graph): Graph, consisting of the validation report
    #   3) results_text (string): String representation of the validation report
    # No furhter processing needed, as interested in rule-based inference, not conformance
    validation_results = validate(
        # Provide data_graph (TBox, ABox)
        data_graph=data_graph,
        # Provide inference_shapes_graph
        shacl_graph=inference_shapes_graph,
        # Activate SHACL's advanced features, needed for sh:SPARQLRule
        advanced=True,
        # Allow iteration of rules to make sure rule depending on each other can be executed
        iterate_rules=True,
        # Allow adding new knowledge to the data_graph
        inplace=True,
        debug=True,
    )

    queries_to_consider = [
        "cyclic_dependency",
        "inappropriate_service_intimacy",
        "megaservice",
        "strong_shared_persistence",
        "weak_shared_persistence",
    ]

    sparql_queries = sparql_query_loader(
        sparql_query_path / "extraction", queries_to_consider
    )

    query_results = querier(sparql_queries, data_graph)

    violations = query_results_processor(query_results)

    for key, violation_list in violations.items():
        print(f"-----Results for {key}-----")
        for violation in violation_list:
            print(violation)
