#!/usr/bin/env bash
set -euo pipefail

python -m pip install --require-hashes -r tools/requirements.txt
python -B .github/scripts/ci/generator.py
