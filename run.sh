#!/usr/bin/env bash
# Build the image and run the app at http://localhost:8000
set -euo pipefail
cd "$(dirname "$0")"

mkdir -p data   # host-side sqlite location (gitignored)
docker build -t visit-app .
docker rm -f visit-app >/dev/null 2>&1 || true
docker run -d --name visit-app -p 8000:8000 -v "$PWD/data:/data" visit-app
echo "Running at http://localhost:8000 (sqlite file: ./data/app.db)"
