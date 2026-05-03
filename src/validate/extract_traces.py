# pylint: disable=missing-module-docstring
import time
import grpc

from generated.query_service_pb2_grpc import QueryServiceStub

from src.utils.telemetry_adapter import (
    service_extractor,
    trace_extractor,
    trace_exporter,
    time_window_generator,
)

from src.utils.paths import testcases_path

if __name__ == "__main__":
    # print("Start Extraction of Traces")

    # Creation of unencrypted channel, responsible for handling connections to gRPC server
    # localhost:16685 refers to the gRPC endpoint of Jaeger
    channel = grpc.insecure_channel("localhost:16685")

    # Creation of QueryServiceStub, with the stub representing the client, knowing the methods of the accessed service endpoint
    client = QueryServiceStub(channel=channel)
    # print("Channel and QueryServiceStub created")

    # Extract available services
    services = service_extractor(client)
    # print(f"Detected services: {services}")

    # Generate time window in which to extract traces
    start, end = time_window_generator(window_size=60)

    start_time_trace_extraction = time.perf_counter()
    # Extract traces
    traces = trace_extractor(client, services, start, end)
    end_time_trace_extraction = time.perf_counter()

    # Export traces to file
    trace_exporter(traces)

    print(
        f"Time used to extract traces: {end_time_trace_extraction - start_time_trace_extraction}"
    )

    FILENAME = testcases_path / "extracted_test_cases.textproto"

    with open(FILENAME, "r", encoding="utf-8") as f:
        line_count = sum(1 for _ in f)

    print(f"Number of lines: {line_count}")
