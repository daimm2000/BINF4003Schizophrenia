#!/bin/bash
set -euo pipefail
judge_dir="$(cd "$(dirname "$0")" && pwd)"
judge_out="$judge_dir/../outputs/llm_judge_taxonomy_v05"
provider="${1:-preview}"
if [ "$#" -gt 0 ]; then shift; fi
selection=all
case "${1:-}" in A|B|C|all) selection="$1"; shift;; esac
if [ "$selection" != all ]; then set -- --task "$selection" "$@"; fi
case "$provider" in
 gpt)
  run_name=sol_medium_tax05
  python3 "$judge_dir/judge.py" run --out "$judge_out" --model gpt-6.2-sol --reasoning-effort medium --run-name "$run_name" "$@"
  ;;
 claude)
  run_name=sonnet55_medium_tax05
  python3 "$judge_dir/claude_judge.py" run --out "$judge_out" --model claude-sonnet-5-5 --reasoning-effort medium --run-name "$run_name" "$@"
  ;;
 preview)
  python3 "$judge_dir/judge.py" run --out "$judge_out" "$@"
  exit 0
  ;;
 *) echo 'Usage: bash run_taxonomy_v05.sh [gpt|claude|preview] [A|B|C|all] [--execute]'; exit 2;;
esac
if [ -d "$judge_out/runs/$run_name" ]; then
 python3 "$judge_dir/summarize_taxonomy_v05.py" --out "$judge_out" --run-name "$run_name"
fi
