# pylint: disable=missing-module-docstring
from pathlib import Path
from rdflib import Graph
from rdflib.query import Result


def graph_loader(graph_path: Path, graph_format: str = "turtle") -> Graph:
    """
    Loads a graph from the given file path and format.
    Params:
        graph_path (Path): Path to the graph file.
        graph_format (str): Format of the graph file (default: "turtle").
    Returns:
        Graph: Loaded RDFLib Graph object.
    Raises:
        Exception: If there is an issue while loading the graph.
    """
    try:
        graph = Graph().parse(graph_path, format=graph_format)
        print(f"Graph loaded; it consists of {len(graph)} statements")
        return graph
    except Exception as e:
        print(f"Error while loading Graph from {graph_path}: {e}")
        raise


def sparql_query_loader(
    sparql_query_path: Path, queries_of_interest: list[str]
) -> dict[str, str]:
    """
    Loads SPARQL query files from a given directory and returns a dictionary of selected queries.
    Params:
        sparql_query_path (Path): The path to the directory containing SPARQL query files.
        queries_of_interest (list[str]): List of query identifiers (filenames without extension) to consider.
    Returns:
        sparql_queries (dict[str, str]): A dictionary where the key is the query identifier (filename without extension) and the value is the query string.
    Raises:
        None
    """
    sparql_queries = {}
    # Fetch all files within the sparql_query_path having a suffix of .rq
    for rqfile in sparql_query_path.glob("*.rq"):
        with open(rqfile, mode="r", encoding="utf-8") as query:
            # Generate query_identifier based on the filename, without its suffix
            query_identifier = rqfile.stem

            # Drop SPARQL query if not interested in, add to sparql_query dictionary otherwise
            if query_identifier not in queries_of_interest:
                print(f"Dropped SPARQL query {query_identifier}")
                continue

            # When adding, use query_identified as the key and the SPARQL query as the value
            sparql_queries[query_identifier] = query.read()
            print(
                f"Added SPARQL query {query_identifier} to the sparql_queries dictionary"
            )
    return sparql_queries


def querier(queries: dict[str, str], data_graph: Graph) -> dict[str, Result]:
    """
    Executes a set of SPARQL queries on the given RDFLib Graph.
    Params:
        queries (dict[str, str]): Dictionary with query identifiers as keys and SPARQL query strings as values.
        data_graph (Graph): The RDFLib Graph on which to execute the queries.
    Returns:
        query_results (dict[str, Result]): Dictionary with query identifiers as keys and SPARQL query results as values.
    Raises:
        None
    """
    query_results = {}
    # Fetch both identifier and query
    for query_identifier, query in queries.items():
        # Perform query, save result under the query_identifier key
        query_results[query_identifier] = data_graph.query(query)
    print(f"Queries {queries.keys()} successfully executed")
    return query_results


def query_variables_extractor(query_results: dict[str, Result]) -> dict[str, list[str]]:
    """
    Generates a mapping from query identifiers to their variable names.
    Params:
        query_results (dict[str, Result]): Dictionary, with query identifiers as keys and SPARQL query results as values.
    Returns:
        query_variables (dict[str, list[str]]): Dictionary, mapping each query identifier to a list of variable names (as strings) found in its result.
    Raises:
        None
    """
    query_variables = {
        key: [str(var) for var in value.vars] for key, value in query_results.items()
    }
    print(f"Query variables sucessfully extracted: {query_variables.items()}")
    return query_variables


def query_results_processor(
    query_results: dict[str, Result],
) -> dict[str, list[dict[str, str]]]:
    """
    Processes SPARQL query results and structures them by query identifier.
    Params:
        query_results (dict[str, Result]): Dictionary, with query identifiers as keys and SPARQL query results as values.
    Returns:
        dict[str, list[dict[str, str]]]: Dictionary, mapping each query identifier to a list of result dictionaries,
        where each result dictionary maps variable names to their string values.
    Raises:
        None
    """
    # Instantiate empty dictionary to store violations
    violations = {}

    query_variables = query_variables_extractor(query_results)

    for k, v in query_results.items():

        # Instantiate empty list to store results for the specific query
        results_per_query = []

        # Extract variable names for the specific query
        variables = query_variables.get(k)

        # Process each result row
        for value in v:
            # The results are tuples of values in the same order as your SELECT arguments. Alternatively, the values can be accessed by variable name,
            # either as attributes, or as items, e.g. row.b and row["b"] are equivalent.
            # Details see https://rdflib.readthedocs.io/en/stable/intro_to_sparql/
            # Generate dictionary of variable names and their string values
            result = {var: str(value.get(var)) for var in variables}
            results_per_query.append(result)

        # Store all results for the specific query under its identifier
        violations[k] = results_per_query

    return violations
