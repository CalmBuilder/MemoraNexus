#!/bin/bash
set -e

# Writes the OpenAPI spec to memoranexus-docs/static/openapi.json.
# The docs site reads that file directly, so no docs build is needed here.

cd "$(dirname "$0")/../memoranexus-dev"
uv run generate-openapi
