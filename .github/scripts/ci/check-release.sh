#!/usr/bin/env bash
set -euo pipefail

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
"${CXX:-c++}" -std=c++20 -Iinclude tests/consumer/main.cpp -o "$work/standalone"
"$work/standalone"
python3 -B .github/scripts/ci/version.py
python3 -B .github/scripts/ci/test_release.py
