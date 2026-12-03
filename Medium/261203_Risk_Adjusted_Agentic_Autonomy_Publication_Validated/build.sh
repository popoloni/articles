#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p figures formulas tables .build/asset_pdf .build/logs
python3 source/build.py "$@"
