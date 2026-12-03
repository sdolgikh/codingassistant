#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
DOCKER_WORKSPACE_PATH="${LOCAL_WORKSPACE_FOLDER:-${ROOT_DIR}}"
SPEC_PATH="${ROOT_DIR}/out/openapi.yaml"
OUTPUT_PATH="${ROOT_DIR}/frontend/src/gen"
GENERATOR_IMAGE="harbor.sapient.ru/wizard/python:3.14-deb13-openapi-generator"

cd "${ROOT_DIR}"
poetry run python -m backend.dashboard.cli dump-openapi

if [[ ! -f "${SPEC_PATH}" ]]; then
    printf 'OpenAPI specification not found: %s\n' "${SPEC_PATH}" >&2
    exit 1
fi

if ! command -v docker >/dev/null 2>&1; then
    printf 'Docker is required to generate the API client.\n' >&2
    exit 127
fi

mkdir -p "${OUTPUT_PATH}"
find "${OUTPUT_PATH}" -mindepth 1 ! -path "${OUTPUT_PATH}/.gitignore" -exec rm -rf -- {} +

docker run --rm \
    --mount "type=bind,source=${DOCKER_WORKSPACE_PATH},target=/workspace" \
    "${GENERATOR_IMAGE}" \
    openapi-generator-cli generate \
    --input-spec /workspace/out/openapi.yaml \
    --generator-name typescript-fetch \
    --output /workspace/frontend/src/gen
