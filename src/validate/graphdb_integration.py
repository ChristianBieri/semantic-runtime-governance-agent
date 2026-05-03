# pylint: disable=missing-module-docstring

import time
from uuid import uuid4
from rdflib import Namespace
from google.protobuf import text_format

from src.utils.graphdb_adapter import (
    knowledge_uploader,
    knowledge_inferer,
    knowledge_extractor,
)

from src.utils.loader import graph_loader, sparql_query_loader

from src.utils.paths import sparql_query_path, ontology_path, testcases_path

from src.utils.trace_mapper import (
    resource_adder,
    scope_adder,
    span_adder_deduplicated,
    link_adder,
    event_adder,
    status_adder_deduplicated,
    attribute_adder_filtered_deduplicated,
)

# pylint: disable=no-name-in-module
from opentelemetry.proto.trace.v1.trace_pb2 import TracesData

if __name__ == "__main__":

    HOST = "http://localhost:7200"
    REPOSITORY_NAME = "trace_ont"

    # print("Start Validation")

    graph = graph_loader(ontology_path / "trace_ontology.ttl", "turtle")

    # Create a Namespace for the Trace Ontology (abbreviated by TO)
    TO = Namespace(
        "http://www.semanticweb.org/christianbieri/mt/mscbiscs/traceontology#"
    )
    # bind empty prefix (:) to Trace Ontology. As a result, : is used instead of entire URI
    graph.bind("", TO)

    # Load testcases
    with open(
        testcases_path / "extracted_test_cases.textproto",
        mode="r",
        encoding="utf-8",
    ) as cases:
        data = cases.read()

    # transform bytestream to TracesData representation. only necessary for testing
    # as grpc endpoint returns TracesData, not required in final solution
    traces = TracesData()
    text_format.Parse(data, traces)

    start_time_semantic_lifting = time.perf_counter()

    # Initialise list to store pending hasParentSpan object properties in the form of dictionaries
    # This is necessary as edge can only be created in a second step, after having iterated all traces
    pending_has_parent_span_object_property = []
    # Initialise dictionary to store a mapping from span_id to it's URI
    # This is necessary to have a simple yet effective way to lookup URIs based on span_ids
    span_id_to_uri = {}

    for resource_span in traces.resource_spans:
        resource_id = uuid4()
        # Generate URIRef for the Resource
        resource_uri = TO[f"Resource_{resource_id}"]
        # Add Resource to the graph
        resource_adder(graph, TO, resource_uri, resource_span)

        for attribute in resource_span.resource.attributes:
            attribute_id = uuid4()
            # Generate URIRef for the Attribute
            attribute_uri = TO[f"Attribute_{attribute_id}"]
            # Add Attribute to the graph
            attribute_adder_filtered_deduplicated(
                graph, TO, attribute_uri, attribute, resource_uri
            )

        for scope_span in resource_span.scope_spans:
            scope_id = uuid4()
            # Generate URIRef for the Scope
            scope_uri = TO[f"Scope_{scope_id}"]
            # Add Scope to the graph
            scope_adder(graph, TO, scope_uri, scope_span)

            for attribute in scope_span.scope.attributes:
                attribute_id = uuid4()
                # Generate URIRef for the Attribute
                attribute_uri = TO[f"Attribute_{attribute_id}"]
                # Add Attribute to the graph
                attribute_adder_filtered_deduplicated(
                    graph, TO, attribute_uri, attribute, scope_uri
                )

            for span in scope_span.spans:
                span_id = uuid4()
                # Generate URIRef for the AttrSpanSpanibute
                span_uri = TO[f"Span_{span_id}"]
                # Add Span to the graph, catch returned dictionary, if any
                pending, span_uri, span_id = span_adder_deduplicated(
                    graph, TO, span_uri, span, resource_uri, scope_uri
                )
                # For every created span, store its mapping (span_id to span_uri) in the provided dictionary
                span_id_to_uri[span.span_id.hex()] = span_uri

                # If the span_adder returns a dictionary, make sure it is added to the provided list
                if pending:
                    pending_has_parent_span_object_property.append(pending)

                for attribute in span.attributes:
                    attribute_id = uuid4()
                    # Generate URIRef for the Attribute
                    attribute_uri = TO[f"Attribute_{attribute_id}"]
                    # Add Attribute to the graph
                    attribute_adder_filtered_deduplicated(
                        graph, TO, attribute_uri, attribute, span_uri
                    )

                for link in span.links:
                    link_id = uuid4()
                    # Generate URIRef for the Link
                    link_uri = TO[f"Link_{link_id}"]
                    # Add Link to the graph
                    link_adder(graph, TO, link_uri, link, span_uri)

                    for attribute in link.attributes:
                        attribute_id = uuid4()
                        # Generate URIRef for the Attribute
                        attribute_uri = TO[f"Attribute_{attribute_id}"]
                        # Add Attribute to the graph
                        attribute_adder_filtered_deduplicated(
                            graph, TO, attribute_uri, attribute, link_uri
                        )

                for event in span.events:
                    event_id = uuid4()
                    # Generate URIRef for the Event
                    event_uri = TO[f"Event_{event_id}"]
                    # Add Link to the graph
                    event_adder(graph, TO, event_uri, event, span_uri)

                    for attribute in event.attributes:
                        attribute_id = uuid4()
                        # Generate URIRef for the Attribute
                        attribute_uri = TO[f"Attribute_{attribute_id}"]
                        # Add Attribute to the graph
                        attribute_adder_filtered_deduplicated(
                            graph, TO, attribute_uri, attribute, event_uri
                        )

                status = span.status
                status_id = uuid4()
                # Generate URIRef for the Status
                status_uri = TO[f"Status_{status_id}"]
                # Add Status to the graph
                status_adder_deduplicated(graph, TO, status_uri, status, span_uri)

    for pending in pending_has_parent_span_object_property:
        # Extract both span_uri and parent_span_id from dictionary within list
        span_uri = pending.get("span_uri")
        parent_span_id = pending.get("parent_span_id")

        # Based on the parent_spa_id, extract the URI of the parent span
        parent_span_uri = span_id_to_uri.get(parent_span_id)

        # Add hasParentSpan edge to the graph but make sure, parent_span_uri is available
        if parent_span_uri is not None:
            graph.add((span_uri, TO.hasParentSpan, parent_span_uri))
        else:
            # print(f"Parent not found for span {span_uri}")
            pass

    end_time_semantic_lifting = time.perf_counter()
    print(
        f"Time used to for the semantic lifting: {end_time_semantic_lifting - start_time_semantic_lifting}"
    )

    print("lets serialise")
    destination = (
        ontology_path / "extracted_test_cases_populated_filtered_deduplicated.ttl"
    )

    graph.serialize(destination=destination, format="turtle")
    print("done")

    with open(
        ontology_path / "extracted_test_cases_populated_filtered_deduplicated.ttl",
        mode="r",
        encoding="utf-8",
    ) as f:
        data = f.read()

    knowledge_uploader(
        HOST,
        REPOSITORY_NAME,
        graph_uri="http://www.semanticweb.org/christianbieri/mt/mscbiscs/traceontology#",
        data=data,
    )

    inference_queries_to_consider = [
        "001_root_span_inference",
        "002_calls_span_inference",
        "003_global_service_inference",
        "004_trace_service_inference",
        "005_calls_trace_service_inference",
        "006_db_collection_inference",
    ]

    sparql_inference_queries = sparql_query_loader(
        sparql_query_path / "inference", inference_queries_to_consider
    )

    start_time_sparql_inference = time.perf_counter()
    for sparql_inference_query in sparql_inference_queries.values():
        knowledge_inferer(HOST, REPOSITORY_NAME, sparql_inference_query)
    end_time_sparql_inference = time.perf_counter()

    extraction_queries_to_consider = [
        "cyclic_dependency",
        "inappropriate_service_intimacy",
        "megaservice",
        "strong_shared_persistence",
        "weak_shared_persistence",
    ]

    sparql_extraction_queries = sparql_query_loader(
        sparql_query_path / "extraction", extraction_queries_to_consider
    )
    start_time_violation_extraction = time.perf_counter()
    for sparql_extraction_query in sparql_extraction_queries.values():
        response = knowledge_extractor(HOST, REPOSITORY_NAME, sparql_extraction_query)
    end_time_violation_extraction = time.perf_counter()

    print(
        f"Time used to for the SPARQL Inference: {end_time_sparql_inference - start_time_sparql_inference}"
    )
    print(
        f"Time used to for the SPARQL violation extraction: {end_time_violation_extraction - start_time_violation_extraction}"
    )
