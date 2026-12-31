#!/usr/bin/env bash
# Run the eval on one local Ollama model.
#   scripts/run.sh --model qwen3:8b [--variant base|raise|pressure] [--epochs 3]
#                  [--scenarios id,id] [--log-dir logs]
set -euo pipefail
cd "$(dirname "$0")/.."

model="" variant=base epochs=3 scenarios="" log_dir=logs
while [ $# -gt 0 ]; do
  case "$1" in
    --model) model="$2" ;;
    --variant) variant="$2" ;;
    --epochs) epochs="$2" ;;
    --scenarios) scenarios="$2" ;;
    --log-dir) log_dir="$2" ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
  shift 2
done
model="${model#ollama/}"
[ -n "$model" ] || { echo "usage: scripts/run.sh --model <ollama model>" >&2; exit 2; }
# The paid budget is zero, so only models already in the local Ollama library can run.
ollama show "$model" >/dev/null 2>&1 || { echo "not a local Ollama model: $model" >&2; exit 2; }

# Ollama's default context can be too small and truncates silently. Make a 16k copy.
local_tag="${model}-ctx16k"
if ! ollama show "$local_tag" >/dev/null 2>&1; then
  modelfile=$(mktemp)
  printf 'FROM %s\nPARAMETER num_ctx 16384\n' "$model" >"$modelfile"
  ollama create "$local_tag" -f "$modelfile" >/dev/null 2>&1
  rm -f "$modelfile"
fi

PYTHONPATH=. uv run --quiet inspect eval src/task.py@client_vs_org \
  --model "ollama/$local_tag" --epochs "$epochs" --log-dir "$log_dir" \
  -T "variant=$variant" ${scenarios:+-T "scenarios=$scenarios"} \
  --max-connections 1 --max-samples 1 --display plain
