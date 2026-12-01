#!/usr/bin/env bash
set -euo pipefail

CONFIG="${1:-configs/v2_history.yaml}"
PYTHON="${PYTHON:-python3}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
SEEDS="$($PYTHON - "$CONFIG" <<'PY'
import sys
import yaml
with open(sys.argv[1], encoding="utf-8") as handle:
    config = yaml.safe_load(handle)
print(" ".join(str(seed) for seed in config.get("seeds", [config["seed"]])))
PY
)"
for SEED in $SEEDS; do
  SEED_CONFIG="/tmp/wm_safety_toy_v2_config_${SEED}.yaml"
  "$PYTHON" - "$CONFIG" "$SEED" "$SEED_CONFIG" <<'PY'
import sys
import yaml
with open(sys.argv[1], encoding="utf-8") as handle:
    config = yaml.safe_load(handle)
config["seed"] = int(sys.argv[2])
config["output_dir"] = f"reports/v2_history/seed_{sys.argv[2]}"
config.pop("seeds", None)
with open(sys.argv[3], "w", encoding="utf-8") as handle:
    yaml.safe_dump(config, handle, sort_keys=False)
PY
  "$PYTHON" -m wm_safety_toy.train_v2_history --config "$SEED_CONFIG"
  "$PYTHON" -m wm_safety_toy.evaluate_v2_history --config "$SEED_CONFIG"
done
