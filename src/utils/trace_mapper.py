# pylint: disable=missing-module-docstring
import hashlib

from typing import Union, Any
from rdflib import URIRef, Literal, Namespace, Graph
from rdflib.namespace import RDF

# pylint: disable=no-name-in-module
from opentelemetry.proto.trace.v1.trace_pb2 import (
    ResourceSpans,
    ScopeSpans,
    Span,
    Status,
)
from opentelemetry.proto.common.v1.common_pb2 import KeyValue

# Based on official OTLP Protobuf trace schema
# trace.proto https://github.com/open-telemetry/opentelemetry-proto/blob/main/opentelemetry/proto/trace/v1/trace.proto
# resource.proto https://github.com/open-telemetry/opentelemetry-proto/blob/main/opentelemetry/proto/resource/v1/resource.proto
# common.proto https://github.com/open-telemetry/opentelemetry-proto/blob/main/opentelemetry/proto/common/v1/common.proto

# Values are directly extraced from classes, without providing any default values.
# Providing such values is considered unnecessary, as if no value is found, default values from protobuf are taken


def resource_adder(
    graph: Graph, ns: Namespace, resource_uri: URIRef, resource_span: ResourceSpans
) -> None:
    """
    Adds a Resource entity to the given RDF graph, including its schema_url and dropped_attributes_count.
    Parameters:
        graph (Graph): The RDF graph to which the Resource will be added.
        ns (Namespace): The namespace to use
        resource_uri (URIRef): The URI under which the Resource will be added to the graph.
        resource_span (ResourceSpans): The ResourceSpans object from which the properties are extracted.
    Returns:
        None
    Raises:
        None
    """
    schema_url = resource_span.schema_url
    # dropped_attributes_count further nested withn resource
    dropped_attributes_count = resource_span.resource.dropped_attributes_count

    graph.add((resource_uri, RDF.type, ns.Resource))
    graph.add((resource_uri, ns.schema_url, Literal(schema_url)))
    graph.add(
        (resource_uri, ns.dropped_attributes_count, Literal(dropped_attributes_count))
    )


def scope_adder(
    graph: Graph, ns: Namespace, scope_uri: URIRef, scope_span: ScopeSpans
) -> None:
    """
    Adds a Scope entity to the given RDF graph, including its name, version, dropped_attributes_count, and schema_url.
    Parameters:
        graph (Graph): The RDF graph to which the Scope will be added.
        ns (Namespace): The namespace to use
        scope_uri (URIRef): The URI under which the Scope will be added to the graph.
        scope_span (ScopeSpans): The ScopeSpans object from which the properties are extracted.
    Returns:
        None
    Raises:
        None
    """
    schema_url = scope_span.schema_url
    scope = scope_span.scope
    name = scope.name
    dropped_attributes_count = scope.dropped_attributes_count
    version = scope.version

    graph.add((scope_uri, RDF.type, ns.Scope))
    graph.add((scope_uri, ns.name, Literal(name)))
    graph.add((scope_uri, ns.version, Literal(version)))
    graph.add(
        (scope_uri, ns.dropped_attributes_count, Literal(dropped_attributes_count))
    )
    graph.add((scope_uri, ns.schema_url, Literal(schema_url)))


def span_adder(
    graph: Graph,
    ns: Namespace,
    span_uri: URIRef,
    span: Span,
    resource_ref_uri: URIRef,
    scope_ref_uri: URIRef,
) -> Union[dict[str, str], None]:
    """
    Adds a Span entity to the given RDF graph, including trace_id, span_id, parent_span_id, trace_state and flags, name, kind,
    start_time_unix_nano, end_time_unix_nano, dropped_attributes_count, dropped_events_count, dropped_links_count and edges
    to the associated Resource and Scope. Furthermore, if present, a dictionary, consisting of the span_uri and
    parent_spand_id is returned which can be used to create a hasParentSpan edge subsequently.
    Parameters:
        graph (Graph): The RDF graph to which the Span will be added.
        ns (Namespace): The namespace to use.
        span_uri (URIRef): The URI under which the Span will be added to the graph.
        span (Span): The span object from which the properties are extracted.
        resource_ref_uri (URIRef): The URI of the associated Resource.
        scope_ref_uri (URIRef): The URI of the associated Scope.
    Returns:
        Union[dict[str, str], None]: Dictionary, containing span_uri and parent_span_id that can be used to create
        a hasParentSpand edge subsequenty, if parent_span_id is set, None instead.
    Raises:
        None
    """
    # for trace_id, span_id and parent_span_id, convert byte stream into hexadecimal representation
    trace_id = span.trace_id.hex()
    span_id = span.span_id.hex()
    parent_span_id = span.parent_span_id.hex()
    trace_state = span.trace_state
    flags = span.flags
    name = span.name
    kind = span.kind
    start_time = span.start_time_unix_nano
    end_time = span.end_time_unix_nano
    dropped_attributes_count = span.dropped_attributes_count
    dropped_events_count = span.dropped_events_count
    dropped_links_count = span.dropped_links_count

    graph.add((span_uri, RDF.type, ns.Span))
    graph.add((span_uri, ns.trace_id, Literal(trace_id)))
    graph.add((span_uri, ns.span_id, Literal(span_id)))
    graph.add((span_uri, ns.parent_span_id, Literal(parent_span_id)))
    graph.add((span_uri, ns.trace_state, Literal(trace_state)))
    graph.add((span_uri, ns.flags, Literal(flags)))
    graph.add((span_uri, ns.name, Literal(name)))
    graph.add((span_uri, ns.kind, Literal(kind)))
    graph.add((span_uri, ns.start_time_unix_nano, Literal(start_time)))
    graph.add((span_uri, ns.end_time_unix_nano, Literal(end_time)))
    graph.add(
        (
            span_uri,
            ns.dropped_attributes_count,
            Literal(dropped_attributes_count),
        )
    )
    graph.add((span_uri, ns.dropped_events_count, Literal(dropped_events_count)))
    graph.add((span_uri, ns.dropped_links_count, Literal(dropped_links_count)))

    # Add hasResource and hasScope edges to associated Resource and Scope
    graph.add((span_uri, ns.hasResource, resource_ref_uri))
    graph.add((span_uri, ns.hasScope, scope_ref_uri))
    # Check if parent_span_id is set, if so, return dictionary for further processing of hasParentSpan edge
    if parent_span_id:
        return {"span_uri": span_uri, "parent_span_id": parent_span_id}

    # If parent_span_id is not set, None is returned
    return None


def span_adder_deduplicated(
    graph: Graph,
    ns: Namespace,
    span_uri: URIRef,
    span: Span,
    resource_ref_uri: URIRef,
    scope_ref_uri: URIRef,
) -> tuple[dict[str, str], str, str]:
    """
    Deduplicates and adds a Span entity to the given RDF graph, including trace_id, span_id, parent_span_id, trace_state and flags, name, kind,
    start_time_unix_nano, end_time_unix_nano, dropped_attributes_count, dropped_events_count, dropped_links_count and edges
    to the associated Resource and Scope. Furthermore, if present, a tuple consisting of a dictionary, if present, consisting of the span_uri and
    parent_spand_id, span_uri and span_id is returned which can be used to create a hasParentSpan edge subsequently.
    Parameters:
        graph (Graph): The RDF graph to which the Span will be added.
        ns (Namespace): The namespace to use.
        span_uri (URIRef): The URI under which the Span will be added to the graph.
        span (Span): The span object from which the properties are extracted.
        resource_ref_uri (URIRef): The URI of the associated Resource.
        scope_ref_uri (URIRef): The URI of the associated Scope.
    Returns:
        tuple[dict[str, str], str, str]: Tuple consisting of a dictionary, if present, consisting of the span_uri and
    parent_spand_id, span_uri and span_id is returned which can be used to create a hasParentSpan edge subsequently.
    Raises:
        None
    """
    # for trace_id, span_id and parent_span_id, convert byte stream into hexadecimal representation
    trace_id = span.trace_id.hex()
    span_id = span.span_id.hex()
    parent_span_id = span.parent_span_id.hex()
    trace_state = span.trace_state
    flags = span.flags
    name = span.name
    kind = span.kind
    start_time = span.start_time_unix_nano
    end_time = span.end_time_unix_nano
    dropped_attributes_count = span.dropped_attributes_count
    dropped_events_count = span.dropped_events_count
    dropped_links_count = span.dropped_links_count

    # Deduplication based on status.message and status.code
    span_id_gen = generate_id(trace_id, span_id)
    span_uri = ns[f"Span_{span_id_gen}"]

    graph.add((span_uri, RDF.type, ns.Span))
    graph.add((span_uri, ns.trace_id, Literal(trace_id)))
    graph.add((span_uri, ns.span_id, Literal(span_id)))
    graph.add((span_uri, ns.parent_span_id, Literal(parent_span_id)))
    graph.add((span_uri, ns.trace_state, Literal(trace_state)))
    graph.add((span_uri, ns.flags, Literal(flags)))
    graph.add((span_uri, ns.name, Literal(name)))
    graph.add((span_uri, ns.kind, Literal(kind)))
    graph.add((span_uri, ns.start_time_unix_nano, Literal(start_time)))
    graph.add((span_uri, ns.end_time_unix_nano, Literal(end_time)))
    graph.add(
        (
            span_uri,
            ns.dropped_attributes_count,
            Literal(dropped_attributes_count),
        )
    )
    graph.add((span_uri, ns.dropped_events_count, Literal(dropped_events_count)))
    graph.add((span_uri, ns.dropped_links_count, Literal(dropped_links_count)))

    # Add hasResource and hasScope edges to associated Resource and Scope
    graph.add((span_uri, ns.hasResource, resource_ref_uri))
    graph.add((span_uri, ns.hasScope, scope_ref_uri))
    # Check if parent_span_id is set, if so, return dictionary for further processing of hasParentSpan edge
    if parent_span_id:
        return (
            {"span_uri": span_uri, "parent_span_id": parent_span_id},
            span_uri,
            span_id,
        )

    return (
        {},
        span_uri,
        span_id,
    )


def link_adder(
    graph: Graph,
    ns: Namespace,
    link_uri: URIRef,
    link: Span.Link,
    span_reference_uri: URIRef,
) -> None:
    """
    Adds a Link entity to the given RDF graph, including its trace_id, span_id, trace_state, dropped_attributes_count, and flags.
    Furthermore, it creates an edge from the associated Span to this Link.
    Parameters:
        graph (Graph): The RDF graph to which the Link will be added.
        ns (Namespace): The namespace to use.
        link_uri (URIRef): The URI under which the Link will be added to the graph.
        link (Link): The Link object from which the properties are extracted.
        span_reference_uri (URIRef): The URI of the associated Span.
    Returns:
        None
    Raises:
        None
    """
    # for trace_id and span_id, convert byte stream into hexadecimal representation
    trace_id = link.trace_id.hex()
    span_id = link.span_id.hex()
    trace_state = link.trace_state
    dropped_attributes_count = link.dropped_attributes_count
    flags = link.flags

    graph.add((link_uri, RDF.type, ns.Link))
    graph.add((link_uri, ns.trace_id, Literal(trace_id)))
    graph.add((link_uri, ns.span_id, Literal(span_id)))
    graph.add((link_uri, ns.trace_state, Literal(trace_state)))
    graph.add(
        (link_uri, ns.dropped_attributes_count, Literal(dropped_attributes_count))
    )
    graph.add((link_uri, ns.flags, Literal(flags)))
    # Add hasLink edge to associated Span
    graph.add((span_reference_uri, ns.hasLink, link_uri))


def event_adder(
    graph: Graph,
    ns: Namespace,
    event_uri: URIRef,
    event: Span.Event,
    span_reference_uri: URIRef,
) -> None:
    """
    Adds an Event entity to the given RDF graph, including its time_unix_nano, name, and dropped_attributes_count.
    Furthermore, it creates an edge from the associated Span to this Event.
    Parameters:
        graph (Graph): The RDF graph to which the Event will be added.
        ns (Namespace): The namespace to use.
        event_uri (URIRef): The URI under which the Event will be added to the graph.
        event (Event): The Event object from which the properties are extracted.
        span_reference_uri (URIRef): The URI of the associated Span.
    Returns:
        None
    Raises:
        None
    """
    time_unix_nano = event.time_unix_nano
    name = event.name
    dropped_attributes_count = event.dropped_attributes_count

    graph.add((event_uri, RDF.type, ns.Event))
    graph.add((event_uri, ns.time_unix_nano, Literal(time_unix_nano)))
    graph.add((event_uri, ns.name, Literal(name)))
    graph.add(
        (event_uri, ns.dropped_attributes_count, Literal(dropped_attributes_count))
    )
    # Add hasEvent edge to associated Span
    graph.add((span_reference_uri, ns.hasEvent, event_uri))


def status_adder(
    graph: Graph,
    ns: Namespace,
    status_uri: URIRef,
    status: Status,
    span_reference_uri: URIRef,
):
    """
    Adds a Status entity to the given RDF graph, including its message and code.
    Furthermore, it creates an edge from the associated Span to this Status.
    Parameters:
        graph (Graph): The RDF graph to which the Status will be added.
        ns (Namespace): The namespace to use.
        status_uri (URIRef): The URI under which the Status will be added to the graph.
        status (Status): The Status object from which the properties are extracted.
        span_reference_uri (URIRef): The URI of the associated Span.
    Returns:
        None
    Raises:
        None
    """
    message = status.message
    code = status.code
    graph.add((status_uri, RDF.type, ns.Status))
    graph.add((status_uri, ns.message, Literal(message)))
    graph.add((status_uri, ns.code, Literal(code)))
    # Add hasStatus edge to associated
    graph.add((span_reference_uri, ns.hasStatus, status_uri))


def status_adder_deduplicated(
    graph: Graph,
    ns: Namespace,
    status_uri: URIRef,
    status: Status,
    span_reference_uri: URIRef,
):
    """
    Deduplicates and adds a Status entity to the given RDF graph, including its message and code.
    Furthermore, it creates an edge from the associated Span to this Status.
    Parameters:
        graph (Graph): The RDF graph to which the Status will be added.
        ns (Namespace): The namespace to use.
        status_uri (URIRef): The URI under which the Status will be added to the graph.
        status (Status): The Status object from which the properties are extracted.
        span_reference_uri (URIRef): The URI of the associated Span.
    Returns:
        None
    Raises:
        None
    """
    message = status.message
    code = status.code

    # Deduplication based on status.message and status.code
    status_id = generate_id(message, code)
    status_uri = ns[f"Status_{status_id}"]

    graph.add((status_uri, RDF.type, ns.Status))
    graph.add((status_uri, ns.message, Literal(message)))
    graph.add((status_uri, ns.code, Literal(code)))
    # Add hasStatus edge to associated
    graph.add((span_reference_uri, ns.hasStatus, status_uri))


def attribute_adder(
    graph: Graph,
    ns: Namespace,
    attribute_uri: URIRef,
    attribute: KeyValue,
    reference_uri: URIRef,
):
    """
    Adds an Attribute entity to the given RDF graph, including its key and value.
    Furthermore, it creates an edge from the referenced entity (e.g. Resource, Scope, Span, etc.) to this Attribute.
    Parameters:
        graph (Graph): The RDF graph to which the Attribute will be added.
        ns (Namespace): The namespace to use.
        attribute_uri (URIRef): The URI under which the Attribute will be added to the graph.
        attribute (KeyValue): The Attribute object from which the key and value are extracted.
        reference_uri (URIRef): The URI of the entity (e.g. Resource, Scope, Span, etc.) to which this Attribute belongs.
    Returns:
        None
    Raises:
        None
    """
    key = attribute.key
    value = extract_any_value(attribute.value)

    graph.add((attribute_uri, RDF.type, ns.Attribute))
    graph.add((attribute_uri, ns.attr_key, Literal(key)))
    graph.add((attribute_uri, ns.attr_value, Literal(value)))
    # Add hasAttribute edge to associated entity
    graph.add((reference_uri, ns.hasAttribute, attribute_uri))


def attribute_adder_filtered(
    graph: Graph,
    ns: Namespace,
    attribute_uri: URIRef,
    attribute: KeyValue,
    reference_uri: URIRef,
):
    """
    Filters (service.name","db.namespace","db.collection.name") and adds attribute entity to the given RDF graph, including its key and value.
    Furthermore, it creates an edge from the referenced entity (e.g. Resource, Scope, Span, etc.) to this Attribute.
    Parameters:
        graph (Graph): The RDF graph to which the Attribute will be added.
        ns (Namespace): The namespace to use.
        attribute_uri (URIRef): The URI under which the Attribute will be added to the graph.
        attribute (KeyValue): The Attribute object from which the key and value are extracted.
        reference_uri (URIRef): The URI of the entity (e.g. Resource, Scope, Span, etc.) to which this Attribute belongs.
    Returns:
        None
    Raises:
        None
    """
    key = attribute.key
    value = extract_any_value(attribute.value)

    if key in ["service.name", "db.namespace", "db.collection.name"]:

        graph.add((attribute_uri, RDF.type, ns.Attribute))
        graph.add((attribute_uri, ns.attr_key, Literal(key)))
        graph.add((attribute_uri, ns.attr_value, Literal(value)))
        # Add hasAttribute edge to associated entity
        graph.add((reference_uri, ns.hasAttribute, attribute_uri))
    else:
        pass


def attribute_adder_filtered_deduplicated(
    graph: Graph,
    ns: Namespace,
    attribute_uri: URIRef,
    attribute: KeyValue,
    reference_uri: URIRef,
):
    """
    Filters (service.name","db.namespace","db.collection.name"), deduplicates and adds attribute entity to the given RDF graph, including its key and value.
    Furthermore, it creates an edge from the referenced entity (e.g. Resource, Scope, Span, etc.) to this Attribute.
    Parameters:
        graph (Graph): The RDF graph to which the Attribute will be added.
        ns (Namespace): The namespace to use.
        attribute_uri (URIRef): The URI under which the Attribute will be added to the graph.
        attribute (KeyValue): The Attribute object from which the key and value are extracted.
        reference_uri (URIRef): The URI of the entity (e.g. Resource, Scope, Span, etc.) to which this Attribute belongs.
    Returns:
        None
    Raises:
        None
    """
    key = attribute.key
    value = extract_any_value(attribute.value)

    if key in ["service.name", "db.namespace", "db.collection.name"]:

        # Deduplication based on key and value
        attribute_id = generate_id(key, value)
        attribute_uri = ns[f"Attribute_{attribute_id}"]

        graph.add((attribute_uri, RDF.type, ns.Attribute))
        graph.add((attribute_uri, ns.attr_key, Literal(key)))
        graph.add((attribute_uri, ns.attr_value, Literal(value)))
        # Add hasAttribute edge to associated entity
        graph.add((reference_uri, ns.hasAttribute, attribute_uri))
    else:
        pass


def generate_id(*args: Any) -> str:
    """
    Generates a hash-based ID from any number of arguments.
    All arguments are converted to string and concatenated with ':' as separator.
    Parameters:
        *args (Any): Any values to include in the hash.
    Returns:
        hash_str (str): A shortened SHA256 hash (first 16 hex digits) of the concatenated string.
    Raises:
        None
    """
    raw_str = ":".join(str(arg) for arg in args).encode("utf-8")
    hash_str = hashlib.sha256(raw_str).hexdigest()[:16]
    return hash_str


def extract_any_value(attribute_value) -> Union[Any, None]:
    """
    Extracts the actual value from a Protobuf AttributeValue object, supporting all possible oneof types.
    Parameters:
        attribute_value: The Protobuf AttributeValue object (e.g. attribute.value) from which to extract the value.
    Returns:
        The extracted value (str, int, bool, float, bytes, etc.), or None if no value is set.
    Raises:
        None
    """
    # Protobuf oneof field: string_value, int_value, bool_value, double_value, bytes_value, etc., can be extracted with DESCRIPTOR.fields
    for field in attribute_value.DESCRIPTOR.fields:
        if attribute_value.HasField(field.name):
            return getattr(attribute_value, field.name)
    # return None if no value is set
    return None
