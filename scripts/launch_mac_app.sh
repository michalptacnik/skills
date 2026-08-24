#!/bin/zsh
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PID_FILE="$ROOT_DIR/.proofreader.pid"
LOG_FILE="$ROOT_DIR/proofreader.log"
URL="${PROOFREADER_URL:-http://127.0.0.1:8766}"
PORT="${PROOFREADER_PORT:-8766}"
PYTHON_BIN="$ROOT_DIR/.venv/bin/python"
APP_FILE="$ROOT_DIR/web_app.py"

"$ROOT_DIR/scripts/bootstrap_mac.sh"

if [[ "${1:-}" == "--restart" && -f "$PID_FILE" ]]; then
  old_pid="$(cat "$PID_FILE" 2>/dev/null || true)"
  if [[ -n "${old_pid:-}" ]] && kill -0 "$old_pid" >/dev/null 2>&1; then
    kill "$old_pid" >/dev/null 2>&1 || true
    sleep 1
  fi
  rm -f "$PID_FILE"
fi

if [[ -f "$PID_FILE" ]]; then
  existing_pid="$(cat "$PID_FILE" 2>/dev/null || true)"
  if [[ -n "${existing_pid:-}" ]] && kill -0 "$existing_pid" >/dev/null 2>&1; then
    if [[ "${PROOFREADER_SKIP_BROWSER:-0}" != "1" ]]; then
      open "$URL" >/dev/null 2>&1 || true
    fi
    exit 0
  fi
fi

nohup env PROOFREADER_PORT="$PORT" "$PYTHON_BIN" -B "$APP_FILE" >>"$LOG_FILE" 2>&1 &
server_pid=$!
echo "$server_pid" > "$PID_FILE"

for _ in {1..80}; do
  if curl -fsS "$URL" >/dev/null 2>&1; then
    if [[ "${PROOFREADER_SKIP_BROWSER:-0}" != "1" ]]; then
      open "$URL" >/dev/null 2>&1 || true
    fi
    exit 0
  fi
  sleep 0.5
done

if [[ "${PROOFREADER_NO_DIALOGS:-0}" != "1" ]]; then
  osascript -e "display alert \"Local Proofreader\" message \"Aplikace se nespustila včas. Zkontroluj log: $LOG_FILE\" as critical"
fi
echo "Aplikace se nespustila včas. Zkontroluj log: $LOG_FILE" >&2
exit 1
