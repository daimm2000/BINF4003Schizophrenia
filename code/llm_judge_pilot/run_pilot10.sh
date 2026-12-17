#!/bin/bash
# Preview by default. Paid requests require an explicit --execute argument.
set -euo pipefail
SCZ_JUDGE_SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SCZ_JUDGE_ROOT="$(cd "$SCZ_JUDGE_SCRIPT_DIR/.." && pwd)"
SCZ_JUDGE_TASK="${1:-all}"
if [ "$#" -gt 0 ]; then shift; fi
SCZ_JUDGE_OUT="$SCZ_JUDGE_ROOT/outputs/llm_judge_pilot_v02"
SCZ_JUDGE_RUN="sol_medium_10A10B10C_neutral01"

if [ "$SCZ_JUDGE_TASK" = "summary" ]; then
  exec python3 "$SCZ_JUDGE_SCRIPT_DIR/judge.py" summarize \
    --out "$SCZ_JUDGE_OUT" --run-name "$SCZ_JUDGE_RUN" "$@"
fi

SCZ_JUDGE_ARGS=(run --out "$SCZ_JUDGE_OUT" \
  --model gpt-6.2-sol --reasoning-effort medium --run-name "$SCZ_JUDGE_RUN")
case "$SCZ_JUDGE_TASK" in
  A|B|C) SCZ_JUDGE_ARGS+=(--task "$SCZ_JUDGE_TASK") ;;
  all) ;;
  *) echo 'Usage: bash run_pilot10.sh {A|B|C|all} [--execute], or summary' >&2; exit 2 ;;
esac
exec python3 "$SCZ_JUDGE_SCRIPT_DIR/judge.py" "${SCZ_JUDGE_ARGS[@]}" "$@"
