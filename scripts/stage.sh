#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf .build-src
mkdir -p .build-src
cp -R app assets requirements.txt .build-src/
find .build-src -type d -name __pycache__ -prune -exec rm -rf {} +
