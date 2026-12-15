#!/usr/bin/env bash
# Run all tests inside the container image
set -euo pipefail
cd "$(dirname "$0")"
docker build -t visit-app .
docker run --rm visit-app pytest -q
