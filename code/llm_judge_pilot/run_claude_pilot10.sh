#!/bin/bash
# Same frozen pilot as GPT; separate Claude API key and run directory.
set -euo pipefail
SCZ_CLAUDE_DIR="$(cd "$(dirname "$0")" && pwd)"
SCZ_CLAUDE_TASK="${1:-all}"
if [ "$#" -gt 0 ]; then shift; fi
case "$SCZ_CLAUDE_TASK" in
  summary) exec python3 "$SCZ_CLAUDE_DIR/claude_judge.py" summarize "$@" ;;
  check-auth) exec python3 "$SCZ_CLAUDE_DIR/claude_judge.py" check-auth "$@" ;;
  A|B|C) exec python3 "$SCZ_CLAUDE_DIR/claude_judge.py" run --task "$SCZ_CLAUDE_TASK" "$@" ;;
  all) exec python3 "$SCZ_CLAUDE_DIR/claude_judge.py" run "$@" ;;
  *) echo 'Usage: bash run_claude_pilot10.sh {A|B|C|all|check-auth} [--execute], or summary' >&2; exit 2 ;;
esac
