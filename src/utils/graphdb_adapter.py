# pylint: disable=missing-module-docstring

from urllib.parse import quote
import requests


def knowledge_uploader(
    host: str, repository_name: str, graph_uri: str, data: str, timeout: int = 6000
) -> None:
    """
    Uploads RDF data to a triple store repository.
    Parameters:
        host (str): Base URL of the triple store.
        repository_name (str): Name of the target repository.
        graph_uri (str): URI of the target graph.
        data (str): RDF data in Turtle format.
        timeout (int): Timeout for the request in seconds (default: 6000).
    Raises:
        requests.exceptions.HTTPError: If an HTTP error occurs during upload.
        requests.exceptions.RequestException: If a general request error occurs.
    Returns:
        None
    """
    url = f"{host}/repositories/{repository_name}/statements?context={quote(f'<{graph_uri}>')}"
    try:
        response = requests.post(
            url, headers={"Content-Type": "text/turtle"}, data=data, timeout=timeout
        )
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        print("HTTP error occurred:", e)
        raise
    except requests.exceptions.RequestException as e:
        print("A request error occurred:", e)
        raise


def knowledge_inferer(host: str, repository_name: str, query: str, timeout: int = 6000):
    """
    Executes a SPARQL UPDATE query on a triple store repository to apply inference rules or updates.
    Params:
        host (str): Base URL of the triple store.
        repository_name (str): Name of the target repository.
        query (str): SPARQL UPDATE query.
        timeout (int): Timeout for the request in seconds (default: 6000).
    Raises:
        requests.exceptions.HTTPError: If an HTTP error occurs during the request.
        requests.exceptions.RequestException: If a general request error occurs.
    """
    try:
        response = requests.post(
            url=f"{host}/repositories/{repository_name}/statements",
            headers={"Content-Type": "application/sparql-update"},
            data=query,
            timeout=timeout,
        )
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        print("HTTP error occurred:", e)
    except requests.exceptions.RequestException as e:
        print("A request error occurred:", e)


def knowledge_extractor(
    host: str, repository_name: str, query: str, timeout: int = 6000
) -> requests.Response:
    """
    Executes a SPARQL SELECT query on a triple store repository and returns the response.
    Parameters:
        host (str): Base URL of the triple store.
        repository_name (str): Name of the target repository.
        query (str): SPARQL SELECT query.
        timeout (int): Timeout for the request in seconds (default: 6000).
    Returns:
        Response: Response object containing the query results.
    Raises:
        requests.exceptions.HTTPError: If an HTTP error occurs during the query.
        requests.exceptions.RequestException: If a general request error occurs.
    """
    try:
        response = requests.get(
            url=f"{host}/repositories/{repository_name}",
            headers={"Accept": "application/sparql-results+json"},
            params={"query": query},
            timeout=timeout,
        )
        response.raise_for_status()
        return response
    except requests.exceptions.HTTPError as e:
        print("HTTP error occurred:", e)
        raise
    except requests.exceptions.RequestException as e:
        print("A request error occurred:", e)
        raise
