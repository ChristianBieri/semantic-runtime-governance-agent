#!/bin/bash

set -e

rm -rf opentelemetry
mkdir -p opentelemetry

python3.12 -m grpc_tools.protoc \
  --proto_path=protobufs \
  --proto_path=protobufs/google \
  --python_out=. \
  --grpc_python_out=. \
  $(find protobufs/opentelemetry -name "*.proto")

find opentelemetry -type d -exec touch {}/__init__.py \;

echo "Openetelemetry Protobufs Generation Done"
