#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
exec python3 -B abc20_v15.py "$@"
