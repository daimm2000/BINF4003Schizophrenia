#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python3 first.py
shasum -a 256 -c first.sha256
python3 shared.py
shasum -a 256 -c shared.sha256
python3 search.py
python3 arm_a.py
shasum -a 256 -c A.sha256
python3 arm_b.py
shasum -a 256 -c B.sha256
python3 finalize.py
node book.mjs
python3 save.py
python3 validate.py
