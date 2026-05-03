# pylint: disable=missing-module-docstring
import time
from typing import Union, Tuple
import grpc

# pylint: disable=no-name-in-module
from google.protobuf.timestamp_pb2 import Timestamp

from generated.query_service_pb2_grpc import QueryServiceStub

# pylint: disable=no-name-in-module
from generated.query_service_pb2 import (
    GetServicesRequest,
    FindTracesRequest,
    TraceQueryParameters,
)

from src.utils.paths import testcases_path


def service_extractor(client: QueryServiceStub) -> Union[list, None]:
    """
    Retrieves a list of services from the QueryService gRPC client.
    Parameters:
        client (QueryServiceStub): An initialized gRPC client for the QueryService.
    Returns:
        Union[list, None]: A list of available services or None if an RPC error occurs.
    Raises:
        None
    """
    # Creation of request object for service retrieval
    service_request = GetServicesRequest()

    try:
        services = client.GetServices(service_request)
        return services.services
    except grpc.RpcError as e:
        print(f"An error occurred while extracting services: {e}")
        return None


def time_window_generator(window_size: int = 60) -> Tuple[Timestamp, Timestamp]:
    """
    Generates a time window (start and end) in UTC based on the current time.
    Parameters:
        window_size (int): The size of the time window in seconds (default: 60).
    Returns:
        tuple: A tuple containing two Timestamp objects (start, end), where start is the current time minus window_size seconds,
        and end is the current time.
    Raises:
        None
    """
    # Returning time in utc, with 7 digits
    time_utc_now = time.time()
    # Removing decimal places
    time_utc_now_seconds = int(time_utc_now)
    # print(f"current time in seconds (unix epoch): {time_utc_now_seconds}")
    time_utc_minus_window_seconds = time_utc_now_seconds - window_size
    # print(
    #     f"Time minus {window_size} seconds in seconds (unix epoch): {time_utc_minus_window_seconds}"
    # )
    start = Timestamp()
    start.seconds = time_utc_minus_window_seconds
    end = Timestamp()
    end.seconds = time_utc_now_seconds
    return start, end


def trace_extractor(
    client: QueryServiceStub, services: list, start: Timestamp, end: Timestamp
) -> Union[list, None]:
    """
    Extracts traces for a list of services within a specified time window from the QueryService gRPC client.
    Parameters:
        client (QueryServiceStub): An initialized gRPC client for the QueryService.
        services (list): A list of service names for which traces should be queried.
        start (Timestamp): The start time of the time window.
        end (Timestamp): The end time of the time window.
    Returns:
        Union[list, None]: A list containing all traces found for the specified services and time window, None if an RPC error occurs.
    Raises:
        None
    """
    # Initialisation of list to collect all extracted traces
    traces = []

    # Iterate over each service and extract its traces
    for service in services:
        # print(f"Extract traces for Service {service}")

        parameters = TraceQueryParameters(
            service_name=service,
            start_time_min=start,
            start_time_max=end,
            search_depth=2000,
        )

        trace_request = FindTracesRequest(query=parameters)
        try:
            traces_per_service = client.FindTraces(trace_request)
            for trace in traces_per_service:
                traces.append(trace)
        except grpc.RpcError as e:
            print(f"An error occurred while extracting services: {e}")
            return None

    return traces


def trace_exporter(traces):
    """
    Exports a list of traces to a text file (traces.json), with each trace written on a separate line.
    Parameters:
        traces (list): List of trace objects to be exported.
    Returns:
        None
    Raises:
        None
    """
    # Open the output file in write mode
    with open(
        testcases_path / "extracted_test_cases.textproto",
        mode="w",
        encoding="utf-8",
    ) as f:
        # Write each trace as a string on a new line
        for trace in traces:
            f.write(str(trace) + "\n")
