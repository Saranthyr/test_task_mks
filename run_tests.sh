#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

# Try a few likely interpreters so the script works both in Docker and locally.
for PY in \
  "/workspace/.venv/bin/python" \
  "/app/.venv/bin/python" \
  "/handler/.venv/bin/python" \
  "$ROOT_DIR/.venv/bin/python" \
  "$(command -v python 2>/dev/null)"
do
  if [ -n "$PY" ] && [ -x "$PY" ]; then
    echo "Using interpreter: $PY"
    exec "$PY" -m pytest "$@"
  fi
done

echo "pytest not found in any expected location" >&2
exit 127
