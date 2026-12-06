#!/usr/bin/env bash
set -euo pipefail
BASE="$(cd "$(dirname "$0")" && pwd)"
PY="$BASE/.venv/bin/python"
[ -x "$PY" ] || PY="python3"
exec "$PY" "$BASE/server.py" "$@"
