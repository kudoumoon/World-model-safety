#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
PYTHON_BIN="${PYTHON:-python3}"
"$PYTHON_BIN" -m wm_safety_toy.train_v3_action_conditioned --config configs/v3_action_conditioned.yaml
exec "$PYTHON_BIN" -m wm_safety_toy.v3_diagnostics --config configs/v3_action_conditioned_eval.yaml
