#!/bin/bash
set -euo pipefail
judge_dir="$(cd "$(dirname "$0")" && pwd)"
judge_out="$judge_dir/../outputs/llm_judge_integrated_C_v04"
provider="${1:-preview}"
if [ "$#" -gt 0 ]; then shift; fi
case "$provider" in
 gpt)
  run_name=sol_medium_C_integrated04
  python3 "$judge_dir/judge.py" run --out "$judge_out" --task C --model gpt-6.2-sol --reasoning-effort medium --run-name "$run_name" "$@"
  ;;
 claude)
  run_name=sonnet55_medium_C_integrated04
  python3 "$judge_dir/claude_judge.py" run --out "$judge_out" --task C --model claude-sonnet-5-5 --reasoning-effort medium --run-name "$run_name" "$@"
  ;;
 preview)
  python3 "$judge_dir/judge.py" run --out "$judge_out" --task C "$@"
  exit 0
  ;;
 *) echo 'Usage: bash run_integrated_c_v04.sh [gpt|claude|preview] [--execute]'; exit 2 ;;
esac
if [ -d "$judge_out/runs/$run_name" ]; then
 python3 "$judge_dir/summarize_integrated_c_v04.py" --out "$judge_out" --run-name "$run_name"
fi
