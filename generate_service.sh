#!/usr/bin/env bash
set -e

rm -rf op
mkdir -p generated

python -m grpc_tools.protoc \
  --proto_path=protobufs \
  --proto_path=protobufs/google \
  --proto_path=protobufs/opentelemetry \
  --python_out=generated \
  --grpc_python_out=generated \
  protobufs/query_service.proto

touch generated/__init__.py

echo "Service Protobufs Generation Done"
