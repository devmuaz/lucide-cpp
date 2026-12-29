#!/usr/bin/env bash
set -euo pipefail

case "$RUNNER_OS" in
  Linux)
    python3 -m venv "$RUNNER_TEMP/format"
    "$RUNNER_TEMP/format/bin/pip" install --require-hashes --only-binary=:all: -r /dev/stdin <<'REQ'
clang-format==23.1.8 --hash=sha256:c19d177badee30701cdfc7d943102a806bf8455bd5061efda2082f68752ef843
REQ
    echo "$RUNNER_TEMP/format/bin" >> "$GITHUB_PATH"
    echo "CHECK_FORMAT=1" >> "$GITHUB_ENV"
    ;;
  Windows)
    echo "CL=/utf-8" >> "$GITHUB_ENV"
    ;;
esac
