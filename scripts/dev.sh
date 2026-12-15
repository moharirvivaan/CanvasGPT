#!/usr/bin/env bash
# Works with the system Bash shipped on macOS. Keep subprocesses attached.
set -eu
cd "$(dirname "$0")/.."
pids=()
shutdown() {
  trap - EXIT INT TERM
  for pid in "${pids[@]}"; do
    kill "$pid" 2>/dev/null || true
  done
  wait || true
}
trap shutdown EXIT
trap 'exit 0' INT TERM

(cd backend && exec .venv/bin/uvicorn canvasgpt.api:app --host 127.0.0.1 --port 8000 --no-access-log --reload --reload-dir canvasgpt) &
pids+=("$!")
(cd backend && exec .venv/bin/python -m canvasgpt.worker) &
pids+=("$!")
(cd web && exec ./node_modules/.bin/vite) &
pids+=("$!")

while true; do
  for pid in "${pids[@]}"; do
    if ! kill -0 "$pid" 2>/dev/null; then
      echo "A CanvasGPT process stopped. See its output above." >&2
      exit 1
    fi
  done
  sleep 1
done
