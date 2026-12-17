#!/bin/bash
set -euo pipefail
judge_dir="$(cd "$(dirname "$0")" && pwd)"
judge_out="$judge_dir/../outputs/llm_judge_extension_v03"
provider="${1:-preview}"
if [ "$#" -gt 0 ]; then shift; fi
case "$provider" in
 gpt)
  python3 "$judge_dir/judge.py" run --out "$judge_out" --task C --model gpt-6.2-sol --reasoning-effort medium --run-name sol_medium_C_extension01 "$@"
  if [ -d "$judge_out/runs/sol_medium_C_extension01" ]; then
   python3 "$judge_dir/summarize_extension_comparison.py" --out "$judge_out" --run-name sol_medium_C_extension01
  fi
  ;;
 claude)
  python3 "$judge_dir/claude_judge.py" run --out "$judge_out" --task C --model claude-sonnet-5-5 --reasoning-effort medium --run-name sonnet55_medium_C_extension01 "$@"
  if [ -d "$judge_out/runs/sonnet55_medium_C_extension01" ]; then
   python3 "$judge_dir/summarize_extension_comparison.py" --out "$judge_out" --run-name sonnet55_medium_C_extension01
  fi
  ;;
 preview)
  python3 "$judge_dir/judge.py" run --out "$judge_out" --task C
  ;;
 *) echo 'Usage: bash run_extension_comparison.sh [gpt|claude|preview] [--execute]'; exit 2 ;;
esac
