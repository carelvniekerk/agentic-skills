#!/usr/bin/env bash
# Every check of the code-projects plugin: scripts, mod and manifests.
set -euo pipefail

ROOT=$(cd -P -- "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
readonly ROOT

for suite in "$ROOT/tests" "$ROOT/tests/acceptance"; do
  uv run -q --no-project --python 3.14 python -m unittest discover -s "$suite"
done
claude plugin test "$ROOT"
claude plugin validate "$ROOT"
claude plugin validate "$ROOT/skills"
