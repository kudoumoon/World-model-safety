#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
PYTHON_BIN="${PYTHON:-python3}"
exec "$PYTHON_BIN" -m wm_safety_toy.select_calibration_operating_point --config configs/v3_fixed_operating_point.yaml
