# pylint: disable=missing-module-docstring

from pathlib import Path

# Determine the root directory of the project
root_path = Path(__file__).parent.parent.parent

# Define file paths for the ontology, SHACL shapes, queries and testcases relative to the project root
ontology_path = root_path / "knowledge" / "ontology"
shacl_shapes_path = root_path / "knowledge" / "shacl"
sparql_query_path = root_path / "knowledge" / "sparql"
testcases_path = root_path / "knowledge" / "testcases"
